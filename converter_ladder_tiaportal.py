import os
import re

RUNGS_FILE = os.path.join(os.path.dirname(__file__), "documentacao", "Ladder", "PI4_teste.rungs")
SCL_OUTPUT = os.path.join(os.path.dirname(__file__), "documentacao", "Ladder", "PI4_teste_TIA_Portal.scl")

def parse_condition_series(series_str):
    """
    Converte expressões Ladder em série/paralelo para sintaxe booleana SCL do TIA Portal.
    Exemplos:
      XIC(A) -> #A
      XIO(A) -> NOT #A
      [XIC(A)XIC(B), XIC(C)] -> ((#A AND #B) OR #C)
      Timer_Castanha_Abre.DN -> #Timer_Castanha_Abre.Q
    """
    series_str = series_str.strip()
    if not series_str:
        return "TRUE"
    
    # Substituir .DN por .Q (padrão IEC TIA Portal para timers TON)
    series_str = series_str.replace(".DN", "_Q")

    terms = []
    i = 0
    n = len(series_str)
    while i < n:
        if series_str[i].isspace():
            i += 1
            continue

        if series_str[i] == '[':
            # Encontrar colchete correspondente
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if series_str[j] == '[':
                    depth += 1
                elif series_str[j] == ']':
                    depth -= 1
                j += 1
            
            inside = series_str[i+1:j-1] if depth == 0 else series_str[i+1:]
            i = j

            # Dividir branches por vírgula no nível 0
            branches = []
            b_start = 0
            b_depth = 0
            for k, ch in enumerate(inside):
                if ch == '[':
                    b_depth += 1
                elif ch == ']':
                    b_depth -= 1
                elif ch == ',' and b_depth == 0:
                    branches.append(inside[b_start:k].strip())
                    b_start = k + 1
            branches.append(inside[b_start:].strip())

            branch_exprs = [parse_condition_series(b) for b in branches if b]
            if len(branch_exprs) > 1:
                terms.append("(" + " OR ".join(branch_exprs) + ")")
            elif branch_exprs:
                terms.append(branch_exprs[0])

        elif series_str.startswith("XIC(", i):
            end = series_str.find(")", i)
            if end != -1:
                tag = series_str[i+4:end].strip()
                if tag.endswith("_Q"):
                    tag_base = tag[:-2]
                    terms.append(f'#{tag_base}.Q')
                else:
                    terms.append(f'#{tag}')
                i = end + 1
            else:
                break
        elif series_str.startswith("XIO(", i):
            end = series_str.find(")", i)
            if end != -1:
                tag = series_str[i+4:end].strip()
                if tag.endswith("_Q"):
                    tag_base = tag[:-2]
                    terms.append(f'NOT #{tag_base}.Q')
                else:
                    terms.append(f'NOT #{tag}')
                i = end + 1
            else:
                break
        else:
            i += 1

    if not terms:
        return "TRUE"
    return " AND ".join(terms)

def rungs_to_scl(rungs_path, scl_path):
    if not os.path.exists(rungs_path):
        print(f"Erro: Arquivo não encontrado: {rungs_path}")
        return

    with open(rungs_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    inputs = []
    outputs = []
    statics = []
    timers = []

    current_section = None
    tag_name = None
    tag_desc = ""
    tag_type = "Bool"

    for line in lines:
        m_sec = re.match(r"^\s*([a-zA-Z0-9_]+):", line)
        if m_sec:
            sec = m_sec.group(1)
            if sec in ("parameters", "localTags", "routines"):
                current_section = sec

        if current_section == "parameters":
            m_name = re.match(r"^\s*-\s*name:\s*([a-zA-Z0-9_]+)", line)
            if m_name:
                tag_name = m_name.group(1)
                tag_desc = ""
            m_desc = re.match(r"^\s*description:\s*(.*)", line)
            if m_desc:
                tag_desc = m_desc.group(1).strip().strip('"')
            m_usage = re.match(r"^\s*usage:\s*([a-zA-Z0-9_]+)", line)
            if m_usage and tag_name:
                u = m_usage.group(1)
                if u == "input":
                    inputs.append((tag_name, tag_desc))
                elif u == "output":
                    outputs.append((tag_name, tag_desc))

        elif current_section == "localTags":
            m_name = re.match(r"^\s*-\s*name:\s*([a-zA-Z0-9_]+)", line)
            if m_name:
                tag_name = m_name.group(1)
                tag_desc = ""
            m_desc = re.match(r"^\s*description:\s*(.*)", line)
            if m_desc:
                tag_desc = m_desc.group(1).strip().strip('"')
            m_type = re.match(r"^\s*dataType:\s*([a-zA-Z0-9_]+)", line)
            if m_type and tag_name:
                dtype = m_type.group(1)
                if dtype.upper() == "TIMER":
                    timers.append((tag_name, tag_desc))
                else:
                    statics.append((tag_name, tag_desc))

    # Leitura do código Ladder
    in_logic = False
    raw_rungs = []
    for line in lines:
        if "content: |-" in line or "content: |" in line:
            in_logic = True
            continue
        if in_logic:
            s = line.strip()
            if s:
                raw_rungs.append(s)

    scl_lines = []
    scl_lines.append('// ==============================================================================')
    scl_lines.append('// PROJETO INTEGRADOR 4 / TCC - IFSC CÂMPUS FLORIANÓPOLIS')
    scl_lines.append('// Bloco de Controle SCL 100% Compatível com Siemens TIA Portal (S7-1200 / S7-1500)')
    scl_lines.append('// Espelhamento 1:1 da Rede de Petri 1-Safe e Tradução Formal do Método do Selo')
    scl_lines.append('// ==============================================================================')
    scl_lines.append('')
    scl_lines.append('FUNCTION_BLOCK "FB_Controle_Celula_Petri"')
    scl_lines.append('{ S7_Optimized_Access := \'TRUE\' }')
    scl_lines.append('VERSION : 0.1')
    scl_lines.append('   VAR_INPUT')
    for name, desc in inputs:
        comment = f" // {desc}" if desc else ""
        scl_lines.append(f'      {name} : Bool;{comment}')
    scl_lines.append('   END_VAR')
    scl_lines.append('')
    scl_lines.append('   VAR_OUTPUT')
    for name, desc in outputs:
        comment = f" // {desc}" if desc else ""
        scl_lines.append(f'      {name} : Bool;{comment}')
    scl_lines.append('   END_VAR')
    scl_lines.append('')
    scl_lines.append('   VAR')
    scl_lines.append('      // --- TEMPORIZADORES PADRÃO IEC (IEC_TIMER / TON) ---')
    for name, desc in timers:
        comment = f" // {desc}" if desc else ""
        scl_lines.append(f'      {name} : TON_TIME;{comment}')
    scl_lines.append('')
    scl_lines.append('      // --- FLAGS DE MEMÓRIA DE ESTADOS (M_n) E TRANSIÇÕES (T_n) ---')
    for name, desc in statics:
        comment = f" // {desc}" if desc else ""
        scl_lines.append(f'      {name} : Bool;{comment}')
    scl_lines.append('   END_VAR')
    scl_lines.append('')
    scl_lines.append('BEGIN')
    scl_lines.append('   // ==============================================================================')
    scl_lines.append('   // EXECUÇÃO CÍCLICA: ATUALIZAÇÃO DE TIMERS, TRANSIÇÕES, ESTADOS E ATUADORES')
    scl_lines.append('   // ==============================================================================')
    scl_lines.append('')

    for rung in raw_rungs:
        if rung.startswith("//"):
            scl_lines.append(f"   {rung}")
            continue

        # Caso A: Temporizador TON
        # XIC(M4_1)TON(Timer_Castanha_Abre,2000,0);
        m_ton = re.match(r"(?:\[)?XIC\(([a-zA-Z0-9_]+)\)(?:\])?TON\(([a-zA-Z0-9_]+),(\d+),(\d+)\);?", rung)
        if m_ton:
            cond_var = m_ton.group(1)
            timer_var = m_ton.group(2)
            time_ms = m_ton.group(3)
            scl_lines.append(f"   #{timer_var}(IN := #{cond_var}, PT := T#{time_ms}MS);")
            continue

        # Caso B: Rungs agrupados com múltiplos OTE:
        # Exemplo: [XIO(M4_1)...OTE(M3),XIO(M8_2)...OTE(M7)];
        clean_rung = rung.rstrip(";")
        if clean_rung.startswith("[") and clean_rung.endswith("]") and clean_rung.count("OTE(") > 1:
            inner = clean_rung[1:-1]
            # Quebra nas vírgulas que separam as branches com OTE
            # regex divide por vírgula logo antes de XIC/XIO
            branches = re.split(r",(?=[X\[])", inner)
            for b in branches:
                m_sub_ote = re.search(r"OTE\(([a-zA-Z0-9_]+)\)", b)
                if m_sub_ote:
                    coil = m_sub_ote.group(1)
                    idx = b.find("OTE(")
                    cond = b[:idx].strip()
                    expr = parse_condition_series(cond)
                    scl_lines.append(f"   #{coil} := {expr};")
            continue

        # Caso C: Rung padrão com uma ou mais bobinas OTE no fim
        # Formato: CONDICOES OTE(Destino); ou CONDICOES [OTE(S1), OTE(S2)];
        ote_matches = re.findall(r"OTE\(([a-zA-Z0-9_]+)\)", rung)
        if not ote_matches:
            continue

        idx_first_ote = rung.find("OTE(")
        cond_raw = rung[:idx_first_ote].rstrip(",[").strip()
        expr = parse_condition_series(cond_raw)

        for coil in ote_matches:
            scl_lines.append(f"   #{coil} := {expr};")

    scl_lines.append('')
    scl_lines.append('END_FUNCTION_BLOCK')

    with open(scl_path, "w", encoding="utf-8") as f:
        f.write("\n".join(scl_lines))

    print(f"[✔] Arquivo TIA Portal SCL gerado com sucesso em:\n    {scl_path}")

if __name__ == "__main__":
    rungs_to_scl(RUNGS_FILE, SCL_OUTPUT)

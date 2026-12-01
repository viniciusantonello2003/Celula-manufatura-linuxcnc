import os
import re
import sys

# ==============================================================================
# VERIFICADOR E DEPURADOR DE LADDER & REDE DE PETRI (IFSC / PI 4)
# Parser autônomo sem dependência externa (suporta formato YAML do studio.rungs)
# ==============================================================================

RUNGS_FILE = os.path.join(os.path.dirname(__file__), "documentacao", "Ladder", "PI4_teste.rungs")
LEGENDA_FILE = os.path.join(os.path.dirname(__file__), "Denford_Mirac_PC", "PetriNet", "Legenda_Lugares_e_Transicoes.md")

class LadderDebugger:
    def __init__(self, rungs_path, legenda_path):
        self.rungs_path = rungs_path
        self.legenda_path = legenda_path
        self.declared_tags = set()
        self.used_tags = set()
        self.ote_coils = []
        self.rungs_lines = []
        self.places_petri = set()
        self.transitions_petri = set()
        self.errors = []
        self.warnings = []
        self.info = []

    def load_rungs(self):
        if not os.path.exists(self.rungs_path):
            self.errors.append(f"Arquivo Ladder não encontrado: {self.rungs_path}")
            return False

        try:
            with open(self.rungs_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            in_logic = False
            in_routines = False
            for line in lines:
                if "routines:" in line:
                    in_routines = True

                # Detecta tags declaradas antes de routines: "- name: TagName"
                if not in_routines:
                    m_tag = re.search(r"^\s*-\s*name:\s*([a-zA-Z0-9_]+)", line)
                    if m_tag:
                        self.declared_tags.add(m_tag.group(1))

                # Detecta início do bloco de lógica
                if "content: |-" in line or "content: |" in line:
                    in_logic = True
                    continue

                if in_logic:
                    stripped = line.strip()
                    if stripped and not stripped.startswith("//"):
                        self.rungs_lines.append(stripped)

            return True
        except Exception as e:
            self.errors.append(f"Falha ao ler o arquivo .rungs: {str(e)}")
            return False

    def load_petri_dictionary(self):
        if not os.path.exists(self.legenda_path):
            self.warnings.append(f"Dicionário da Rede de Petri não encontrado: {self.legenda_path}")
            return False

        with open(self.legenda_path, "r", encoding="utf-8") as f:
            text = f.read()

        # Extrai Lugares: ex: | **$P_0$** | ou | **$P_{4\_1}$** |
        places_raw = re.findall(r"\|\s*\*\*\$P_\{?([a-zA-Z0-9\_]+)\}?\$\*\*", text)
        for p in places_raw:
            p_clean = "P" + p.replace("\\", "")
            self.places_petri.add(p_clean)

        # Extrai Transições: ex: | **$T_{In}$** | ou | **$T_{0\_1}$** |
        trans_raw = re.findall(r"\|\s*\*\*\$T_\{?([a-zA-Z0-9\_]+)\}?\$\*\*", text)
        for t in trans_raw:
            t_clean = "T" + t.replace("\\", "")
            self.transitions_petri.add(t_clean)

        return True

    def check_tags_consistency(self):
        # Encontra todas as tags usadas em instruções XIC(...), XIO(...), OTE(...), OTL(...), OTU(...)
        token_regex = re.compile(r"(XIC|XIO|OTE|OTL|OTU)\(([a-zA-Z0-9_]+)\)")

        for idx, line in enumerate(self.rungs_lines, 1):
            matches = token_regex.findall(line)
            for inst, tag in matches:
                self.used_tags.add(tag)
                if inst in ("OTE", "OTL", "OTU"):
                    self.ote_coils.append((tag, idx, line))

                if tag not in self.declared_tags:
                    self.errors.append(f"[Rung {idx}] Tag '{tag}' utilizada na instrução {inst} mas NÃO declarada nas listas de variáveis!")

        # Checa tags declaradas mas nunca usadas
        for tag in self.declared_tags:
            if tag not in self.used_tags and tag not in ("EnableIn", "EnableOut"):
                self.warnings.append(f"Tag declarada '{tag}' nunca é referenciada na rotina Ladder.")

    def check_duplicate_coils(self):
        # Checa OTE duplicados (bobinas com mesmo destino em rungs distintos)
        coil_counts = {}
        for tag, idx, line in self.ote_coils:
            if tag not in coil_counts:
                coil_counts[tag] = []
            coil_counts[tag].append(idx)

        for tag, lines in coil_counts.items():
            if len(lines) > 1:
                self.warnings.append(f"Bobina OTE('{tag}') acionada em múltiplos degraus: {lines}. Certifique-se de que não haja conflito de varredura.")

    def check_seal_integrity(self):
        # Verifica se as memórias de estado M seguem a estrutura de selo [XIC(in), XIC(Mn)] XIO(...) OTE(Mn)
        state_coils = [tag for tag, idx, line in self.ote_coils if tag.startswith("M") and tag not in ("M0", "M1", "M2", "M3", "M7", "M12", "M16")]

        verified_seals = 0
        for tag in state_coils:
            found = False
            for line in self.rungs_lines:
                if f"OTE({tag})" in line:
                    if f"XIC({tag})" in line and "[" in line:
                        found = True
                        verified_seals += 1
                        break
            if not found:
                self.warnings.append(f"Memória de estado '{tag}' pode estar sem ramo de auto-retenção (Selo) adequado.")

        self.info.append(f"Integridade de Selo: {verified_seals}/{len(state_coils)} memórias de estado verificadas.")

    def check_petri_mirror(self):
        # Verifica se todos os lugares e transições da Petri constam no Ladder
        mapped_places = 0
        for p in self.places_petri:
            m_tag = "M" + p[1:]  # Ex: P4_1 -> M4_1
            p_tag = p            # Ex: P4_1
            if m_tag in self.declared_tags or p_tag in self.declared_tags:
                mapped_places += 1
            else:
                self.warnings.append(f"Lugar da Rede de Petri '{p}' não possui correspondente M... ou P... no Ladder.")

        # Transições diretas injetadas no selo (sem bobina intermediária)
        direct_trans_map = {
            "T0_2": "Robo_Handshake_DO10_1",
            "T2": "LinuxCNC_FimTorneamento_M30",
            "T3": "Sensor_PortaTorno_Aberta",
            "T3_1": "Robo_Handshake_DO10_1",
            "T4": "Robo_Em_Home_DO10_2",
            "T5": "OpenCV_Torno_Reprovado_NOK1",
            "T5_1": "Robo_Handshake_DO10_1",
            "T5_2": "Robo_Handshake_DO10_1",
            "T6": "Robo_Em_Home_DO10_2",
            "T7": "OpenCV_Torno_Aprovado_OK1",
            "T7_2": "Robo_Handshake_DO10_1",
            "T9": "LinuxCNC_FimFresamento_M30",
            "T10": "Sensor_PortaFresa_Aberta",
            "T10_1": "Robo_Handshake_DO10_1",
            "T11": "Robo_Em_Home_DO10_2",
            "T12": "OpenCV_Final_Aprovado_OK2",
            "T12_1": "Robo_Handshake_DO10_1",
            "T12_2": "Robo_Handshake_DO10_1",
            "T13": "Robo_Em_Home_DO10_2",
            "T14": "OpenCV_Final_Reprovado_NOK2",
            "T14_1": "Robo_Handshake_DO10_1",
            "T14_2": "Robo_Handshake_DO10_1",
            "T15": "Robo_Em_Home_DO10_2",
            "TIn": "T_Start"
        }

        mapped_trans = 0
        for t in self.transitions_petri:
            t_tag = t
            if t_tag in self.declared_tags:
                mapped_trans += 1
            elif t_tag in direct_trans_map and direct_trans_map[t_tag] in self.declared_tags:
                mapped_trans += 1
            else:
                self.warnings.append(f"Transição da Rede de Petri '{t}' não mapeada diretamente como tag no Ladder.")

        self.info.append(f"Espelhamento Rede de Petri: {mapped_places}/{len(self.places_petri)} lugares e {mapped_trans}/{len(self.transitions_petri)} transições correlacionadas.")

    def run(self):
        print("===============================================================================")
        print("      VERIFICADOR ESTÁTICO & DEPURADOR LADDER <-> REDE DE PETRI (IFSC)        ")
        print("===============================================================================")
        print(f"Alvo: {self.rungs_path}\n")

        if not self.load_rungs():
            self.print_results()
            return False

        self.load_petri_dictionary()
        self.check_tags_consistency()
        self.check_duplicate_coils()
        self.check_seal_integrity()
        self.check_petri_mirror()
        self.print_results()
        return len(self.errors) == 0

    def print_results(self):
        print(f"Total de Tags Declaradas : {len(self.declared_tags)}")
        print(f"Total de Tags em Uso     : {len(self.used_tags)}")
        print(f"Total de Degraus (Rungs) : {len(self.rungs_lines)}")
        print("-------------------------------------------------------------------------------")

        for inf in self.info:
            print(f"[*] {inf}")

        print("-------------------------------------------------------------------------------")
        if self.errors:
            print(f"\n[!] ERROS CRÍTICOS DETECTADOS ({len(self.errors)}):")
            for err in self.errors:
                print(f"  ❌ {err}")
        else:
            print("\n[✔] NENHUM ERRO CRÍTICO ENCONTRADO! Sintaxe e referências 100% íntegras.")

        if self.warnings:
            print(f"\n[?] AVISOS DE BOAS PRÁTICAS ({len(self.warnings)}):")
            for warn in self.warnings:
                print(f"  ⚠️  {warn}")
        else:
            print("[✔] NENHUM AVISO. Código em total conformidade com as regras de projeto.")

        print("===============================================================================\n")

if __name__ == "__main__":
    debugger = LadderDebugger(RUNGS_FILE, LEGENDA_FILE)
    success = debugger.run()
    sys.exit(0 if success else 1)

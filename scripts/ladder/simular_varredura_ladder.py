import os
import re

RUNGS_FILE = os.path.join(os.path.dirname(__file__), "documentacao", "Ladder", "PI4_teste.rungs")

class LadderSimulator:
    def __init__(self, rungs_file):
        self.rungs_file = rungs_file
        self.rungs = []
        self.tags = {}
        self.load_rungs()

    def load_rungs(self):
        with open(self.rungs_file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        in_logic = False
        for line in lines:
            line_str = line.strip()
            # Tags
            m_tag = re.search(r"^-\s*name:\s*([a-zA-Z0-9_]+)", line_str)
            if m_tag:
                self.tags[m_tag.group(1)] = 0

            if "content: |-" in line_str or "content: |" in line_str:
                in_logic = True
                continue

            if in_logic:
                if line_str and not line_str.startswith("//"):
                    # Pode ter múltiplos rungs separados por ponto e vírgula
                    sub_rungs = [r.strip() for r in line_str.split(";") if r.strip()]
                    self.rungs.extend(sub_rungs)

    def eval_instruction(self, inst, tag, val_in):
        if inst == "XIC":
            return bool(self.tags.get(tag, 0))
        elif inst == "XIO":
            return not bool(self.tags.get(tag, 0))
        elif inst == "OTE":
            self.tags[tag] = 1 if val_in else 0
            return val_in
        return val_in

    def eval_block(self, expr, power_in):
        # Avalia uma rung ou sub-bloco
        # Suporta blocos paralelos [A, B] e blocos seriais XIC()XIO()OTE()
        # Ex: [XIC(T0),XIC(M0)]XIO(M4_1)OTE(M0)
        i = 0
        current_power = power_in

        while i < len(expr):
            if expr[i] == '[':
                # Encontra o fecha correspondente
                depth = 1
                j = i + 1
                while j < len(expr) and depth > 0:
                    if expr[j] == '[': depth += 1
                    elif expr[j] == ']': depth -= 1
                    j += 1
                
                # Conteúdo do branch paralelo: ramos separados por vírgula no nível 0
                branch_content = expr[i+1 : j-1]
                branches = []
                b_depth = 0
                b_start = 0
                for k, ch in enumerate(branch_content):
                    if ch == '[': b_depth += 1
                    elif ch == ']': b_depth -= 1
                    elif ch == ',' and b_depth == 0:
                        branches.append(branch_content[b_start:k])
                        b_start = k + 1
                branches.append(branch_content[b_start:])

                # Avalia os ramos paralelos (OR lógico para entradas, ou múltiplos outputs)
                branch_results = []
                for br in branches:
                    br_res = self.eval_block(br.strip(), current_power)
                    branch_results.append(br_res)

                # Se os ramos foram apenas OTEs (outputs paralelos), current_power se mantém
                # Se foram condições de entrada, current_power = any(branch_results)
                has_in = any("XIC" in br or "XIO" in br for br in branches)
                if has_in:
                    current_power = current_power and any(branch_results)

                i = j
            else:
                # Instrução simples: INST(TAG)
                m = re.match(r"(XIC|XIO|OTE|OTL|OTU)\(([a-zA-Z0-9_]+)\)", expr[i:])
                if m:
                    inst = m.group(1)
                    tag = m.group(2)
                    if inst in ("XIC", "XIO"):
                        res = self.eval_instruction(inst, tag, current_power)
                        current_power = current_power and res
                    elif inst == "OTE":
                        self.eval_instruction(inst, tag, current_power)
                    i += m.end()
                else:
                    i += 1

        return current_power

    def scan_cycle(self):
        # Executa uma varredura completa do ladder
        for r in self.rungs:
            self.eval_block(r, True)

def test_simulation(scenario="OK_TOTAL", max_scans=200):
    sim = LadderSimulator(RUNGS_FILE)
    
    # Condições iniciais
    sim.tags['EnableIn'] = 1
    sim.tags['Robo_Em_Home_DO10_2'] = 1
    sim.tags['Sensor_PortaTorno_Fechada'] = 1
    sim.tags['Sensor_PortaFresa_Fechada'] = 1
    sim.tags['Sensor_Tarugo_Entrada'] = 1
    sim.tags['T_Start'] = 1

    # Timers de pressão / avanço simulados como prontos quando acionados
    sim.tags['Timer_Castanha_Abre'] = 1
    sim.tags['Timer_Castanha_Fecha'] = 1
    sim.tags['Timer_Castanha_Descarga'] = 1
    sim.tags['Timer_Morsa_Abre'] = 1
    sim.tags['Timer_Morsa_Fecha'] = 1
    sim.tags['Timer_Morsa_Descarga'] = 1

    history = []
    robot_busy = 0
    robot_routine = 0
    handshake_pulse_timer = 0
    lathe_running = 0
    mill_running = 0

    log = []
    log.append(f"=== INICIANDO SIMULAÇÃO DE CENÁRIO: {scenario} ===")

    for scan in range(1, max_scans + 1):
        # 1. Atualizar planta / sensores antes da varredura
        
        # Emulação do Robô ABB IRC5
        if sim.tags.get('Out_Robo_Start_Q0_6', 0) == 1 and robot_busy == 0 and handshake_pulse_timer == 0:
            # Robô detectou Start! Decodifica rotina dos bits Q0.2 a Q0.4
            b0 = sim.tags.get('Out_Robo_Bit0_Q0_2', 0)
            b1 = sim.tags.get('Out_Robo_Bit1_Q0_3', 0)
            b2 = sim.tags.get('Out_Robo_Bit2_Q0_4', 0)
            robot_routine = (b2 << 2) | (b1 << 1) | b0
            robot_busy = 6 # Duração do movimento em scans
            sim.tags['Robo_Em_Home_DO10_2'] = 0
            log.append(f"[Scan {scan}] ROBÔ: Iniciou Rotina {robot_routine} (Start Q0.6=1). Saiu de Home.")

        if robot_busy > 0:
            robot_busy -= 1
            if robot_busy == 0:
                # Fim do movimento: volta para Home e dispara pulso DO10_1
                sim.tags['Robo_Em_Home_DO10_2'] = 1
                sim.tags['Robo_Handshake_DO10_1'] = 1
                handshake_pulse_timer = 3 # Pulso dura 3 scans
                log.append(f"[Scan {scan}] ROBÔ: Concluiu Rotina {robot_routine}. Retornou a Home (DO10_2=1). Disparou pulso Handshake DO10_1=1.")
        
        if handshake_pulse_timer > 0:
            handshake_pulse_timer -= 1
            if handshake_pulse_timer == 0:
                sim.tags['Robo_Handshake_DO10_1'] = 0
                log.append(f"[Scan {scan}] ROBÔ: Pulso DO10_1 desativado (retornou a 0).")

        # Emulação da Porta do Torno
        if sim.tags.get('Out_Torno_AbrePorta', 0) == 1:
            sim.tags['Sensor_PortaTorno_Aberta'] = 1
            sim.tags['Sensor_PortaTorno_Fechada'] = 0
        elif sim.tags.get('Out_Torno_FechaPorta', 0) == 1:
            sim.tags['Sensor_PortaTorno_Aberta'] = 0
            sim.tags['Sensor_PortaTorno_Fechada'] = 1

        # Emulação da Usinagem Torno LinuxCNC
        if sim.tags.get('Out_LinuxCNC_Torneamento_Start', 0) == 1:
            if lathe_running == 0:
                lathe_running = 5
                log.append(f"[Scan {scan}] LINUXCNC TORNO: Usinagem iniciada (G-code em execução).")
        
        if lathe_running > 0:
            lathe_running -= 1
            if lathe_running == 0:
                sim.tags['LinuxCNC_FimTorneamento_M30'] = 1
                log.append(f"[Scan {scan}] LINUXCNC TORNO: Usinagem concluída (M30 emitido).")
        else:
            sim.tags['LinuxCNC_FimTorneamento_M30'] = 0

        # Emulação da Porta da Fresa
        if sim.tags.get('Out_Fresa_AbrePorta', 0) == 1:
            sim.tags['Sensor_PortaFresa_Aberta'] = 1
            sim.tags['Sensor_PortaFresa_Fechada'] = 0
        elif sim.tags.get('Out_Fresa_FechaPorta', 0) == 1:
            sim.tags['Sensor_PortaFresa_Aberta'] = 0
            sim.tags['Sensor_PortaFresa_Fechada'] = 1

        # Emulação da Usinagem Fresa LinuxCNC
        if sim.tags.get('Out_LinuxCNC_Fresamento_Start', 0) == 1:
            if mill_running == 0:
                mill_running = 5
                log.append(f"[Scan {scan}] LINUXCNC FRESA: Fresamento iniciado (G-code 4 furos).")

        if mill_running > 0:
            mill_running -= 1
            if mill_running == 0:
                sim.tags['LinuxCNC_FimFresamento_M30'] = 1
                log.append(f"[Scan {scan}] LINUXCNC FRESA: Fresamento concluído (M30 emitido).")
        else:
            sim.tags['LinuxCNC_FimFresamento_M30'] = 0

        # Emulação OpenCV Inspeção 1
        if sim.tags.get('Out_OpenCV_Trigger_Insp1', 0) == 1:
            if scenario == "NOK1_TORNO":
                sim.tags['OpenCV_Torno_Reprovado_NOK1'] = 1
                sim.tags['OpenCV_Torno_Aprovado_OK1'] = 0
                log.append(f"[Scan {scan}] OPENCV 1: Peça REPROVADA (NOK 1 ativado).")
            else:
                sim.tags['OpenCV_Torno_Reprovado_NOK1'] = 0
                sim.tags['OpenCV_Torno_Aprovado_OK1'] = 1
                log.append(f"[Scan {scan}] OPENCV 1: Peça APROVADA (OK 1 ativado).")

        # Emulação OpenCV Inspeção 2
        if sim.tags.get('Out_OpenCV_Trigger_Insp2', 0) == 1:
            if scenario == "NOK2_FRESA":
                sim.tags['OpenCV_Final_Reprovado_NOK2'] = 1
                sim.tags['OpenCV_Final_Aprovado_OK2'] = 0
                log.append(f"[Scan {scan}] OPENCV 2: Peça REPROVADA (NOK 2 ativado).")
            else:
                sim.tags['OpenCV_Final_Reprovado_NOK2'] = 0
                sim.tags['OpenCV_Final_Aprovado_OK2'] = 1
                log.append(f"[Scan {scan}] OPENCV 2: Peça APROVADA (OK 2 ativado).")

        # 2. Executa a varredura do ladder
        sim.scan_cycle()

        # Botão Start só é pulso inicial
        if scan == 2:
            sim.tags['T_Start'] = 0

        # Captura estados M ativos
        active_m = [k for k in sim.tags if k.startswith("M") and sim.tags[k] == 1]
        active_rot = [k for k in sim.tags if k.startswith("Rotina") and sim.tags[k] == 1]
        
        # Detecta mudanças
        state_repr = f"M: {active_m} | Rot: {active_rot} | Q0.6(Start)={sim.tags.get('Out_Robo_Start_Q0_6', 0)}"
        if not history or history[-1] != state_repr:
            log.append(f"[Scan {scan:03d}] {state_repr}")
            history.append(state_repr)

        # Checa conclusão de ciclo
        if "M20" in active_m and scenario == "OK_TOTAL":
            log.append(f"\n[✔] SUCESSO: Ciclo concluído com sucesso em M20 (Peça Aprovada no Palete) no Scan {scan}!")
            return True, log
        elif "M11" in active_m and scenario == "NOK1_TORNO":
            log.append(f"\n[✔] SUCESSO: Ciclo de refugo concluído em M11 (Sucata 1 Torno) no Scan {scan}!")
            return True, log
        elif "M22" in active_m and scenario == "NOK2_FRESA":
            log.append(f"\n[✔] SUCESSO: Ciclo de refugo concluído em M22 (Sucata 2 Fresa) no Scan {scan}!")
            return True, log

    log.append(f"\n[❌] DEADLOCK / TIMEOUT: Ciclo não concluiu em {max_scans} scans!")
    log.append(f"Último estado: {history[-1] if history else 'None'}")
    return False, log

if __name__ == '__main__':
    for sc in ["OK_TOTAL", "NOK1_TORNO", "NOK2_FRESA"]:
        success, logs = test_simulation(sc)
        for l in logs[-15:]:
            print(l)
        print("="*60)

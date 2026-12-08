#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulador Virtual do CLP Twido e Robô ABB IRB 140
Permite testar o Supervisório Mestre em casa sem hardware físico.

Emula:
- 16 Coils Modbus (Representando as saídas %Q0.0 a %Q0.15 ou memórias %M0 a %M15 do Twido)
- 16 Discrete Inputs Modbus (Representando as entradas %I0.0 a %I0.15 do Twido)
- Lógica de resposta do Robô ABB (emula o tempo de movimento das rotinas e emite o pulso de fim de ciclo em %I0.0)
"""

import sys
import os
import time
import threading

# Tenta carregar pyModbusTCP
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Denford_Mirac_PC", "venv_modbus", "lib", "python3.13", "site-packages"))

try:
    from pyModbusTCP.server import ModbusServer, DataBank
except ImportError:
    print("[ERRO] pyModbusTCP nao encontrado! Instale com: pip install pyModbusTCP")
    sys.exit(1)

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 1502

# DataBank customizado para reagir em tempo real aos comandos
class TwidoRobotDataBank(DataBank):
    def __init__(self):
        super().__init__()
        # Inicializa Coils (Saídas/Memórias do Twido) e Inputs (Entradas vindas do robô)
        self.set_coils(0, [False] * 32)
        self.set_discrete_inputs(0, [False] * 32)
        self.robot_busy = False
        self.current_routine = None

    def on_coil_change(self, address, value):
        """Disparado quando um Coil for alterado pelo supervisório"""
        if value and not self.robot_busy:
            # Se for nos canais 0 a 3 (Rotinas 1 a 4 padrao), simula execucao do robo
            if 0 <= address <= 3:
                routine_num = address + 1
                t = threading.Thread(target=self._simulate_robot_routine, args=(routine_num, address), daemon=True)
                t.start()

    def _simulate_robot_routine(self, routine_num, coil_address):
        self.robot_busy = True
        self.current_routine = routine_num
        print(f"\n[ROBÔ ABB SIMULADO] Disparo detectado via Twido Canal {coil_address} (Rotina {routine_num})!")
        print(f"[ROBÔ ABB SIMULADO] Robô saindo do pHome -> Executando trajetória da Rotina {routine_num}...")
        
        # Simula tempo de deslocamento do robô (2.5 segundos)
        time.sleep(2.5)

        print(f"[ROBÔ ABB SIMULADO] Rotina {routine_num} concluida. Robô retornando ao pHome...")
        time.sleep(0.8)

        # Emite o pulso de fim de ciclo (DO10_1 -> %I0.0 do Twido) por 0.5s exatamente como no código RAPID
        print("[ROBÔ ABB SIMULADO] Acionando pulso DO10_1 (0.5s) -> %I0.0 do Twido (Fim de Ciclo)!")
        self.set_discrete_inputs(0, [True])
        time.sleep(0.5)
        self.set_discrete_inputs(0, [False])
        print("[ROBÔ ABB SIMULADO] Robô no pHome e pronto para nova ordem.\n")

        self.robot_busy = False
        self.current_routine = None


def run_simulator():
    db = TwidoRobotDataBank()
    server = ModbusServer(host=SERVER_HOST, port=SERVER_PORT, no_block=True, data_bank=db)
    
    # Intercepta escritas nos Coils
    orig_set_coils = db.set_coils
    def intercepted_set_coils(address, bit_list):
        result = orig_set_coils(address, bit_list)
        for i, val in enumerate(bit_list):
            db.on_coil_change(address + i, val)
        return result
    db.set_coils = intercepted_set_coils

    print("=" * 65)
    print("   SIMULADOR VIRTUAL CLP TWIDO + ROBÔ ABB IRB 140")
    print("=" * 65)
    print(f" Servidor Modbus TCP ativo em: {SERVER_HOST}:{SERVER_PORT}")
    print(" Emulando:")
    print("   - 16 Saidas / Memórias (%M0 a %M15 / %Q0.0 a %Q0.15) no endereço Coil 0..15")
    print("   - 16 Entradas (%I0.0 a %I0.15) no endereço Discrete Input 0..15")
    print("   - Entrada %I0.0 recebe o pulso de Fim de Ciclo (DO10_1) do robô")
    print(" Pressione Ctrl+C para encerrar.")
    print("=" * 65)

    server.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[INFO] Encerrando simulador...")
        server.stop()

if __name__ == "__main__":
    run_simulator()

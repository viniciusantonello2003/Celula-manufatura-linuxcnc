#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulador Local do Servidor Modbus do Torno Denford Mirac / LinuxCNC
Emula as memórias de Holding Registers na porta 1502 para testes locais no Windows:
- HR0 (40001): Status Torno (1=Pronto, 2=Usinando, 3=Erro)
- HR3 (40004): Ferramenta Atual (1 a 8)
- HR4 (40005): Ferramenta Encaixada (1=Sim)
- HR7 (40008): Porta Pneumática (0=Fechada, 1=Aberta)
- HR8 (40009): Castanha Pneumática (0=Fechada, 1=Aberta)
"""

import sys
import os
import time
import threading

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Denford_Mirac_PC", "venv_modbus", "lib", "python3.13", "site-packages"))

try:
    from pyModbusTCP.server import ModbusServer, DataBank
except ImportError:
    print("[ERRO] pyModbusTCP nao instalado!")
    sys.exit(1)

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 1502

class MiracDataBank(DataBank):
    def __init__(self):
        super().__init__()
        # Inicializa registros:
        # HR0 = 1 (Pronto)
        # HR3 = 1 (Ferramenta 1)
        # HR4 = 1 (Encaixada)
        # HR7 = 0 (Porta Fechada)
        # HR8 = 0 (Castanha Fechada)
        regs = [0] * 30
        regs[0] = 1
        regs[3] = 1
        regs[4] = 1
        regs[7] = 0
        regs[8] = 0
        self.set_holding_registers(0, regs)

    def on_holding_registers_change(self, address, from_value, to_value, srv_info=None):
        reg_num = 40001 + address
        print(f"[{time.strftime('%H:%M:%S')}] Comando recebido no Registro HR{address} ({reg_num}): {from_value} -> {to_value}")
        # Se for comando de usinagem no HR1
        if address == 1 and to_value == 1:
            threading.Thread(target=self._simulate_machining, daemon=True).start()

    def _simulate_machining(self):
        print("\n[LINUXCNC SIMULADO] Iniciando ciclo de usinagem G-code...")
        regs = self.get_holding_registers(0, 10)
        regs[0] = 2  # Status Usinando
        self.set_holding_registers(0, regs)
        time.sleep(3.5)
        regs[0] = 1  # Retorna a Pronto
        regs[1] = 0  # Reseta trigger
        self.set_holding_registers(0, regs)
        print("[LINUXCNC SIMULADO] Usinagem concluida com sucesso!\n")

def run():
    db = MiracDataBank()
    server = ModbusServer(host=SERVER_HOST, port=SERVER_PORT, no_block=True, data_bank=db)
    print("=" * 65)
    print("   SIMULADOR LOCAL MODBUS LINUXCNC / TORNO DENFORD MIRAC")
    print("=" * 65)
    print(f" Servidor Modbus ativo em: {SERVER_HOST}:{SERVER_PORT}")
    print(" Emulando os registradores HR0 a HR9 do Torno Mirac.")
    print("=" * 65)
    server.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.stop()

if __name__ == "__main__":
    run()

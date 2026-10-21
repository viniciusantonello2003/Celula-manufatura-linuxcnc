#!/usr/bin/env python3
# ============================================================
# LINUXCNC SERVIDOR MODBUS TCP (ESCRAVO) - LEITURA & ESCRITA
# Porta: 1502
#
# CLP Mestre Siemens = Cliente/Mestre Modbus TCP
# LinuxCNC          = Servidor/Escravo Modbus TCP
#
# Modo de Diagnostico Total Ativo:
# - Imprime em tempo real QUALQUER requisicao de escrita recebida de clientes remotos.
# ============================================================

import os
import sys
import time
import subprocess
from pyModbusTCP.server import ModbusServer, DataBank

# ============================================================
# DATABANK CUSTOMIZADO COM DIAGNÓSTICO TOTAL DE ESCRITA
# ============================================================

class CustomDataBank(DataBank):
    def set_holding_registers(self, address, word_list, srv_info=None):
        # Se a escrita veio de um cliente remoto (CLP) pela rede:
        if srv_info:
            client_ip = srv_info.client.address if hasattr(srv_info, 'client') else "remoto"
            print("=" * 65, flush=True)
            print(f"[{time.strftime('%H:%M:%S')}] >>> ESCRITA MODBUS RECEBIDA DO CLP ({client_ip})", flush=True)
            print(f"       -> Endereço Base PDU : {address}", flush=True)
            print(f"       -> Endereço Modicon  : {40001 + address} (ou {400001 + address})", flush=True)
            print(f"       -> Quantidade Words  : {len(word_list)}", flush=True)
            print(f"       -> Valores Gravados  : {word_list}", flush=True)
            print("=" * 65, flush=True)
        return super().set_holding_registers(address, word_list, srv_info=srv_info)

    def on_holding_registers_change(self, address, from_value, to_value, srv_info=None):
        if srv_info:
            print(f"[{time.strftime('%H:%M:%S')}] [DADO ALTERADO] Reg HR{address} ({40001+address}): {from_value} -> {to_value}", flush=True)


# ============================================================
# FUNÇÕES DE HAL
# ============================================================

def hal_get_sig(name, default=0.0):
    """Lê um sinal HAL pelo nome."""
    try:
        out = subprocess.check_output(
            ["/usr/bin/halcmd", "gets", name],
            text=True,
            stderr=subprocess.DEVNULL
        ).strip()
        return parse_hal_value(out)
    except Exception:
        return default


def hal_get_pin(name, default=0.0):
    """Lê um pino HAL pelo nome."""
    try:
        out = subprocess.check_output(
            ["/usr/bin/halcmd", "getp", name],
            text=True,
            stderr=subprocess.DEVNULL
        ).strip()
        return parse_hal_value(out)
    except Exception:
        return default


def parse_hal_value(value):
    """Converte saída do HAL para número."""
    value = value.strip()
    if value.upper() == "TRUE":
        return 1
    if value.upper() == "FALSE":
        return 0
    try:
        return float(value)
    except Exception:
        return 0.0


def to_u16(value):
    """Converte para registrador Modbus 16 bits."""
    value = int(round(value))
    return value & 0xFFFF


# ============================================================
# EXECUÇÃO DE COMANDOS DO LINUXCNC
# ============================================================

def exec_linuxcnc_cmd(action):
    """Envia comandos para o interpretador LinuxCNC via Python nativo."""
    cmd_map = {
        "run": "c.mode(linuxcnc.MODE_AUTO); c.auto(linuxcnc.AUTO_RUN, 1)",
        "pause": "c.auto(linuxcnc.AUTO_PAUSE)",
        "resume": "c.auto(linuxcnc.AUTO_RESUME)",
        "abort": "c.abort()",
        "estop_reset": "c.state(linuxcnc.STATE_ESTOP_RESET)",
        "machine_on": "c.state(linuxcnc.STATE_ON)",
    }
    action_code = cmd_map.get(action)
    if not action_code:
        return False
    try:
        script = f"import linuxcnc; c = linuxcnc.command(); {action_code}"
        subprocess.run(["python2", "-c", script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0)
        return True
    except Exception as e:
        print(f"Erro ao executar comando LinuxCNC ({action}): {e}", flush=True)
        return False


# ============================================================
# ACIONAMENTO PNEUMÁTICO VIA CANAL OFICIAL DA HAL (wsum.0)
# ============================================================

def send_plc_hardware_cmd(bit_value):
    """
    Envia pulso de comando para o wsum.0.offset, que alimenta o mb2hal
    escrevendo no MW0 do CLP Escravo local com prioridade absoluta.
    MW0:1 (2)  = abrir porta
    MW0:2 (4)  = fechar porta
    MW0:3 (8)  = abrir castanha
    MW0:4 (16) = fechar castanha
    """
    try:
        subprocess.run(["/usr/bin/halcmd", "setp", "wsum.0.offset", str(bit_value)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.3)
        subprocess.run(["/usr/bin/halcmd", "setp", "wsum.0.offset", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as e:
        print(f"Erro ao enviar comando pneumatico via wsum.0: {e}", flush=True)
        return False


# ============================================================
# INICIALIZAÇÃO DO SERVIDOR MODBUS TCP DO LINUXCNC (PORTA 1502)
# ============================================================

custom_databank = CustomDataBank()

server = ModbusServer(
    host="0.0.0.0",
    port=1502,
    no_block=True,
    data_bank=custom_databank
)

print("=" * 65, flush=True)
print(" Servidor Modbus TCP LinuxCNC com Diagnostico Total de Escrita", flush=True)
print(" Porta: 1502 | Ouvindo requisicoes do CLP Siemens...", flush=True)
print("=" * 65, flush=True)

server.start()

# Inicializa registros 0 a 30 zerados
server.data_bank.set_holding_registers(0, [0] * 31)

last_echo = 0

try:
    while True:
        # --------------------------------------------------------
        # 1. LEITURA DE STATUS DO LINUXCNC (HAL)
        # --------------------------------------------------------
        estop_ok = int(hal_get_sig("estop-out", 0))
        prog_running = int(hal_get_pin("halui.program.is-running", 0))
        spindle_on = int(hal_get_sig("spindle-on", 0))
        prog_paused = int(hal_get_pin("halui.program.is-paused", 0))
        mode_auto = int(hal_get_pin("halui.mode.is-auto", 0))

        status_word = 0
        status_word |= (estop_ok & 1) << 0
        status_word |= (prog_running & 1) << 1
        status_word |= (spindle_on & 1) << 2
        status_word |= (prog_paused & 1) << 3
        status_word |= (mode_auto & 1) << 4

        # --------------------------------------------------------
        # 2. VALORES NUMÉRICOS
        # --------------------------------------------------------
        rpm_cmd = hal_get_sig("spindle-cmd-rpm-abs", 0)
        rpm_real = hal_get_sig("spindle-rpm-real", 0)
        ferramenta_atual = hal_get_sig("ferramenta-atual", 0)
        linha_programa = hal_get_pin("motion.program-line", 0)
        pos_x = hal_get_sig("xpos-fb", 0)
        pos_z = hal_get_sig("zpos-fb", 0)

        # --------------------------------------------------------
        # 3. SENSORES FÍSICOS (PORTA, CASTANHA, HARDWARE)
        # --------------------------------------------------------
        porta_aberta = int(hal_get_sig("porta-aberta", 0))
        porta_fechada = int(hal_get_sig("porta-fechada", 0))
        castanha_aberta = int(hal_get_sig("castanha-aberta", 0))
        castanha_fechada = int(hal_get_sig("castanha-fechada", 0))
        clp_ok = int(hal_get_sig("clp-ok", 0))
        ferr_encaixada = int(hal_get_sig("ferramenta-encaixada", 0))

        sensors_word = 0
        sensors_word |= (porta_aberta & 1) << 0
        sensors_word |= (porta_fechada & 1) << 1
        sensors_word |= (castanha_aberta & 1) << 2
        sensors_word |= (castanha_fechada & 1) << 3
        sensors_word |= (clp_ok & 1) << 4
        sensors_word |= (ferr_encaixada & 1) << 5

        # --------------------------------------------------------
        # ATUALIZA BANCO DE LEITURA (HR0 .. HR8)
        # (Passado sem srv_info para nao disparar log de cliente)
        # --------------------------------------------------------
        regs_leitura = [
            to_u16(status_word),       # HR0 (40001)
            to_u16(rpm_cmd),           # HR1 (40002)
            to_u16(rpm_real),          # HR2 (40003)
            to_u16(ferramenta_atual),  # HR3 (40004)
            to_u16(linha_programa),    # HR4 (40005)
            to_u16(pos_x * 100),       # HR5 (40006)
            to_u16(pos_z * 100),       # HR6 (40007)
            to_u16(sensors_word),      # HR7 (40008)
            to_u16(last_echo),         # HR8 (40009)
        ]
        server.data_bank.set_holding_registers(0, regs_leitura)

        # --------------------------------------------------------
        # 4. PROCESSAMENTO DE COMANDOS DE ESCRITA DO CLP (HR10 / 40011)
        # --------------------------------------------------------
        cmd_regs = server.data_bank.get_holding_registers(10, 1)
        if cmd_regs and cmd_regs[0] > 0:
            cmd = cmd_regs[0]
            print(f"[{time.strftime('%H:%M:%S')}] >>> EXECUTANDO ACAO PARA COMANDO HR10 = {cmd}", flush=True)

            # Bit 0 (1): Cycle Start
            if cmd & (1 << 0):
                exec_linuxcnc_cmd("run")

            # Bit 1 (2): Pausar
            if cmd & (1 << 1):
                exec_linuxcnc_cmd("pause")

            # Bit 2 (4): Retomar
            if cmd & (1 << 2):
                exec_linuxcnc_cmd("resume")

            # Bit 3 (8): Abortar
            if cmd & (1 << 3):
                exec_linuxcnc_cmd("abort")

            # Bit 4 (16): Abrir Porta -> MW0 peso 2
            if cmd & (1 << 4):
                send_plc_hardware_cmd(2)

            # Bit 5 (32): Fechar Porta -> MW0 peso 4
            if cmd & (1 << 5):
                send_plc_hardware_cmd(4)

            # Bit 6 (64): Abrir Castanha -> MW0 peso 8
            if cmd & (1 << 6):
                send_plc_hardware_cmd(8)

            # Bit 7 (128): Fechar Castanha -> MW0 peso 16
            if cmd & (1 << 7):
                send_plc_hardware_cmd(16)

            # Bit 8 (256): Reset E-stop
            if cmd & (1 << 8):
                exec_linuxcnc_cmd("estop_reset")

            # Bit 9 (512): Ligar Máquina
            if cmd & (1 << 9):
                exec_linuxcnc_cmd("machine_on")

            last_echo = cmd
            # Limpa o registrador HR10 após o processamento (Handshake automático)
            server.data_bank.set_holding_registers(10, [0])

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Encerrando servidor Modbus...", flush=True)
    server.stop()

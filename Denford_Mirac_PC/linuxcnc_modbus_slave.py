#!/usr/bin/env python3
# ============================================================
# LINUXCNC COMO ESCRAVO MODBUS TCP
# Porta: 1502
#
# Supervisório = mestre Modbus
# LinuxCNC     = escravo Modbus
#
# Este script lê sinais/pinos HAL e disponibiliza em Holding Registers.
# ============================================================

from pyModbusTCP.server import ModbusServer, DataBank
import subprocess
import time


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def hal_get_sig(name, default=0.0):
    """Lê um sinal HAL pelo nome."""
    try:
        out = subprocess.check_output(
            ["halcmd", "gets", name],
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
            ["halcmd", "getp", name],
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
# MAPA MODBUS PARA O SUPERVISÓRIO
# ============================================================
#
# Holding Registers:
#
# HR0 = status geral em bits
#   bit 0 = LinuxCNC habilitado
#   bit 1 = programa rodando
#   bit 2 = spindle ligado
#
# HR1 = RPM comandado
# HR2 = RPM real
# HR3 = ferramenta atual
# HR4 = linha atual do programa, se disponível
# HR5 = posição X x100
# HR6 = posição Z x100
#
# Observação:
# posições negativas são enviadas em complemento de 2.
# ============================================================


# ============================================================
# SERVIDOR MODBUS TCP
# ============================================================

server = ModbusServer(
    host="0.0.0.0",
    port=1502,
    no_block=True
)

print("Iniciando servidor Modbus TCP do LinuxCNC na porta 1502...")
server.start()

try:
    while True:

        # --------------------------------------------------------
        # STATUS GERAL
        # --------------------------------------------------------

        linux_habilitado = int(hal_get_sig("estop-out", 0))
        programa_rodando = int(hal_get_pin("halui.program.is-running", 0))
        spindle_ligado = int(hal_get_sig("spindle-on", 0))

        status = 0
        status |= linux_habilitado << 0
        status |= programa_rodando << 1
        status |= spindle_ligado << 2


        # --------------------------------------------------------
        # VALORES NUMÉRICOS
        # --------------------------------------------------------

        rpm_cmd = hal_get_sig("spindle-cmd-rpm-abs", 0)
        rpm_real = hal_get_sig("spindle-rpm-real", 0)
        ferramenta_atual = hal_get_sig("ferramenta-atual", 0)

        # Pode não existir em todas as configs.
        linha_programa = hal_get_pin("motion.program-line", 0)

        # Posições dos eixos, usando os sinais do seu HAL.
        pos_x = hal_get_sig("xpos-fb", 0)
        pos_z = hal_get_sig("zpos-fb", 0)


        # --------------------------------------------------------
        # REGISTRADORES ENVIADOS AO SUPERVISÓRIO
        # --------------------------------------------------------

        regs = [
            to_u16(status),                 # HR0
            to_u16(rpm_cmd),                # HR1
            to_u16(rpm_real),               # HR2
            to_u16(ferramenta_atual),       # HR3
            to_u16(linha_programa),         # HR4
            to_u16(pos_x * 100),            # HR5
            to_u16(pos_z * 100),            # HR6
        ]

        server.data_bank.set_holding_registers(0, regs)

        time.sleep(0.2)

except KeyboardInterrupt:
    print("Encerrando servidor Modbus...")
    server.stop()

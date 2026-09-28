"""
linuxcnc_client.py
Cliente utilitário para comunicação e automação de comandos com LinuxCNC via SSH.
Permite:
- Verificar conexão SSH
- Consultar status de pinos da HAL (halcmd show pin)
- Verificar status de emergência (E-Stop) e estado dos eixos (X, Z)
- Enviar comandos MDI ou carregar arquivos G-Code
"""

import sys
import subprocess
import argparse

def run_ssh_command(host, user, command, port=22, key_path=None):
    ssh_cmd = ["ssh", "-p", str(port)]
    if key_path:
        ssh_cmd.extend(["-i", key_path])
    ssh_cmd.append(f"{user}@{host}")
    ssh_cmd.append(command)

    try:
        res = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, res.stdout, res.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout ao conectar via SSH."
    except Exception as e:
        return -1, "", str(e)

def check_hal_pins(host, user, pins):
    pin_query = " ".join(pins)
    cmd = f"halcmd show pin {pin_query}"
    return run_ssh_command(host, user, cmd)

def check_safety_status(host, user):
    pins = [
        "halui.estop.is-activated",
        "halui.machine.is-on",
        "halui.joint.0.is-homed", # X axis
        "halui.joint.1.is-homed"  # Z axis
    ]
    code, stdout, stderr = check_hal_pins(host, user, pins)
    if code != 0:
        print(f"[ERRO SSH]: {stderr}")
        return False
    print("=== STATUS DE SEGURANÇA LINUXCNC ===")
    print(stdout)
    return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cliente SSH para LinuxCNC (Denford Mirac)")
    parser.add_argument("--host", default="192.168.1.100", help="IP do host LinuxCNC")
    parser.add_argument("--user", default="cnc", help="Usuário SSH")
    parser.add_argument("--check-safety", action="store_true", help="Verifica E-stop e homing")
    parser.add_argument("--cmd", help="Comando shell arbitrário para executar no LinuxCNC")

    args = parser.parse_args()

    if args.check_safety:
        check_safety_status(args.host, args.user)
    elif args.cmd:
        code, out, err = run_ssh_command(args.host, args.user, args.cmd)
        print(out if code == 0 else f"[ERRO]: {err}")
    else:
        parser.print_help()

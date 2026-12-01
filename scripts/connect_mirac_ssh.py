import paramiko
import sys

host = '172.16.145.141'
user = 'mirac'
passwords = ['miracpc', 'mirac', 'pi9', 'ifsc', 'pi9lam2']

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

connected = False
for pwd in passwords:
    try:
        print(f"Tentando autenticar como {user}@{host} com senha '{pwd}'...")
        client.connect(host, username=user, password=pwd, timeout=5)
        connected = True
        print(f"SUCESSO! Conectado com a senha: '{pwd}'")
        break
    except paramiko.AuthenticationException:
        print(f"Falha de autenticação com a senha: '{pwd}'")
    except Exception as e:
        print(f"Erro na tentativa: {e}")
        break

if not connected:
    print("Nao foi possivel autenticar com as senhas conhecidas.")
    sys.exit(1)

commands = [
    ("Identificação e Uptime", "whoami && hostname && uptime"),
    ("Processo LinuxCNC", "pgrep -a linuxcnc"),
    ("Porta Modbus 1502", "ss -tlpn | grep 1502 || netstat -tlpn | grep 1502 || echo 'Porta 1502 fechada'"),
    ("Pinos HAL Sensores", "halcmd gets porta-aberta; halcmd gets porta-fechada; halcmd gets castanha-aberta; halcmd gets castanha-fechada; halcmd gets estop-out")
]

print("=" * 60)
for title, cmd in commands:
    print(f"\n>>> [{title}]: {cmd}")
    stdin, stdout, stderr = client.exec_command(cmd)
    out = stdout.read().decode('utf-8', errors='ignore').strip()
    err = stderr.read().decode('utf-8', errors='ignore').strip()
    if out:
        print(out)
    if err:
        print(f"[STDERR]: {err}")
print("=" * 60)

client.close()

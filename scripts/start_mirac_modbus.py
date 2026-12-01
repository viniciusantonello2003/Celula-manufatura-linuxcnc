import paramiko
import time

host = '172.16.145.141'
user = 'mirac'
pwd = 'miracpc'

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(host, username=user, password=pwd, timeout=5)

# Start linuxcnc_modbus_slave.py in background
cmd_start = 'nohup python3 "/home/mirac/Área de trabalho/Denford_Mirac_PC/linuxcnc_modbus_slave.py" > /tmp/modbus_slave.log 2>&1 &'
stdin, stdout, stderr = client.exec_command(cmd_start)
stdout.channel.recv_exit_status()

time.sleep(2)

# Check if listening on 1502
stdin, stdout, stderr = client.exec_command('ss -tlpn | grep 1502')
listen_out = stdout.read().decode('utf-8', errors='ignore').strip()

# Check log output
stdin, stdout, stderr = client.exec_command('cat /tmp/modbus_slave.log')
log_out = stdout.read().decode('utf-8', errors='ignore').strip()

client.close()

print("STATUS DA PORTA 1502:\n", listen_out)
print("\nLOG DO SERVIDOR:\n", log_out)

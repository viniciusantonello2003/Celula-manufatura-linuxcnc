import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.145.141', username='mirac', password='miracpc')

cmd = r'''python3 -c "
from pyModbusTCP.client import ModbusClient
cl = ModbusClient(host='127.0.0.1', port=1502, auto_open=True)
regs = cl.read_holding_registers(0, 10)
print('HR0..HR9:', regs)
sensors = regs[7] if regs and len(regs) > 7 else 0
print(f'HR7 (sensors_word = {sensors}):')
print(f'  Bit 0 (porta_aberta)   : {(sensors >> 0) & 1}')
print(f'  Bit 1 (porta_fechada)  : {(sensors >> 1) & 1}')
print(f'  Bit 2 (castanha_aberta): {(sensors >> 2) & 1}')
print(f'  Bit 3 (castanha_fechada): {(sensors >> 3) & 1}')
status = regs[0] if regs and len(regs) > 0 else 0
print(f'HR0 (status_word = {status}):')
print(f'  Bit 0 (estop_ok)       : {(status >> 0) & 1}')
print(f'  Bit 1 (prog_running)   : {(status >> 1) & 1}')
cl.close()
"'''

stdin, stdout, stderr = client.exec_command(cmd)
print(stdout.read().decode('utf-8'))
print(stderr.read().decode('utf-8'))
client.close()

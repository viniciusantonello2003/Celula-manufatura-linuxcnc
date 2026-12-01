import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'''python -c "from pyModbusTCP.client import ModbusClient; cl = ModbusClient(host='127.0.0.1', port=1502, auto_open=True); print('Regs:', cl.read_holding_registers(0, 12)); print('Coils:', cl.read_coils(0, 17)); cl.close()"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("STDOUT:", stdout.read().decode('latin-1'))
print("STDERR:", stderr.read().decode('latin-1'))
c.close()

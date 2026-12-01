import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

# Send a pulse to coil 3 (reset_falha)
cmd = r'''python -c "from pyModbusTCP.client import ModbusClient; cl = ModbusClient(host='127.0.0.1', port=1502, auto_open=True); print('Write coil 3 (reset):', cl.write_single_coil(3, True)); cl.close()"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("RESET:", stdout.read().decode('latin-1'))
c.close()

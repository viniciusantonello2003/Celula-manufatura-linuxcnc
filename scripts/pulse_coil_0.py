import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

# Send a pulse to coil 0 (inspecao_torno)
cmd = r'''python -c "from pyModbusTCP.client import ModbusClient; cl = ModbusClient(host='127.0.0.1', port=1502, auto_open=True); print('Write coil 0:', cl.write_single_coil(0, True)); cl.close()"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("WRITE:", stdout.read().decode('latin-1'))
c.close()

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = '''
python -c "from pyModbusTCP.server import ModbusServer; s = ModbusServer(host='0.0.0.0', port=502, no_block=True); s.start(); print('SERVER IS OPEN:', s.is_run)"
'''
stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps.strip()}"')
out = stdout.read().decode('cp1252', errors='replace')
err = stderr.read().decode('cp1252', errors='replace')
client.close()

print("STDOUT:", out)
print("STDERR:", err)

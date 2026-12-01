import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('type "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI\\controllers\\modbus_controller.py"')
content = stdout.read().decode('utf-8', errors='replace')
client.close()

print(content[:3000])

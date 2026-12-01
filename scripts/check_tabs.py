import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = c.open_sftp()
with sftp.open('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/views/main_view.py', 'r') as f:
    text = f.read().decode('utf-8', errors='ignore')

for line in text.splitlines():
    if 'tab' in line.lower() or 'modbus' in line.lower() or 'sinal' in line.lower():
        print(line[:100])
c.close()

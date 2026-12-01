import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = c.open_sftp()
with sftp.open('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/views/main_view.py', 'r') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'page_io' in line:
        for j in range(max(0, i-5), min(len(lines), i+35)):
            print(f"{j+1}: {lines[j]}", end='')
        break
c.close()

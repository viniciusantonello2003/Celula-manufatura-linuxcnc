import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

bat_content = r'''@echo off
cd /d "C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI"
start "" python main.py
'''

sftp = client.open_sftp()
with sftp.open('C:/run_auto.bat', 'w') as f:
    f.write(bat_content)
sftp.close()

stdin, stdout, stderr = client.exec_command('schtasks /run /tn RunAuto')
out = stdout.read().decode('cp1252', errors='replace')
client.close()

print("TRIGGERED MAIN.PY:", out)

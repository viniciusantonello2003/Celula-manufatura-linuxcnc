import paramiko
import re

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
with sftp.open('C:/Users/Aluno/Desktop/Visual Studio Code.lnk', 'rb') as f:
    data = f.read()
sftp.close()
client.close()

# Look for wide unicode strings
wide = data.decode('utf-16le', errors='ignore')
for line in re.findall(r'[a-zA-Z0-9_:\\\.\-\s]{5,}', wide):
    if any(k in line.lower() for k in ['program', 'users', 'appdata', 'code']):
        print("WIDE:", line.strip())

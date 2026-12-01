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

strings = re.findall(rb'[a-zA-Z0-9_:\\\.\-]{5,}', data)
for s in strings:
    text = s.decode('ascii', errors='ignore')
    if 'code' in text.lower() or 'exe' in text.lower():
        print("FOUND STRING:", text)

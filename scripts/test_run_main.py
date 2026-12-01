import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'cd /d "C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI" && python main.py'
stdin, stdout, stderr = client.exec_command(cmd)
# Read just for 2 seconds to see if it immediately errors or stays running
import time
time.sleep(2)
# If it's running, exec_command won't finish, so we check if there is immediate stderr
err = ""
while stderr.channel.recv_stderr_ready():
    err += stderr.read(1024).decode('cp1252', errors='replace')
out = ""
while stdout.channel.recv_ready():
    out += stdout.read(1024).decode('cp1252', errors='replace')

client.close()
print("OUT:", out)
print("ERR:", err)

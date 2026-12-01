import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
with sftp.open('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/controllers/main_controller.py', 'r') as f:
    text = f.read().decode('utf-8')
sftp.close()
client.close()

with open('main_controller_local.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("DOWNLOADED main_controller.py, size:", len(text))

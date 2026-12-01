import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('type "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI\\models\\inspection_flow_model.py"')
content = stdout.read().decode('utf-8', errors='replace')
client.close()

with open('flow_model_local.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("DOWNLOADED flow_model, size:", len(content))

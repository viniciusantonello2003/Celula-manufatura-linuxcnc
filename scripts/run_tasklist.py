import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('tasklist')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

for line in content.splitlines():
    if any(k in line.lower() for k in ['code', 'tia', 'portal', 'python', 'devenv']):
        print(line)

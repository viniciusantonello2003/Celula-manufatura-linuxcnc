import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('netstat -ano | findstr :502')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

print("PORT 502 USAGE:")
print(content)

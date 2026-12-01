import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('netstat -ano | findstr :1502')
out = stdout.read().decode('cp1252', errors='replace')
stdin2, stdout2, stderr2 = client.exec_command('tasklist')
tasks = stdout2.read().decode('cp1252', errors='replace')
client.close()

print("PORT 1502:")
print(out)

print("PYTHON TASKS:")
for line in tasks.splitlines():
    if any(k in line.lower() for k in ['python', 'code', 'sistemadevisao']):
        print(line)

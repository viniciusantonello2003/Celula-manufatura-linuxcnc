import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command('schtasks /query /tn RunAuto /xml')
content = stdout.read().decode('utf-16le', errors='replace')
client.close()

print(content[:2000])

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = 'Get-Process -Name "Code" -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, MainWindowTitle'
stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps}"')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

print("RUNNING CODE PROCESSES:")
print(content)

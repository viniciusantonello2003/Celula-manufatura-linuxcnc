import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = r'''
$code = "C:\Users\Aluno\AppData\Local\Programs\Microsoft VS Code\Code.exe"
$folder = "C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI"
$cmd = "`"$code`" `"$folder`""
Invoke-WmiMethod -Class Win32_Process -Name Create -ArgumentList $cmd
'''
stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps.strip()}"')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

print("WMI CREATE RESULT:")
print(content)

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = '''
$vs = Get-ChildItem -Path "C:\\Program Files*", "C:\\Users\\Aluno\\AppData\\Local\\Programs" -Filter "*code.exe*" -Recurse -Depth 3 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName
$devenv = Get-ChildItem -Path "C:\\Program Files*" -Filter "*devenv.exe*" -Recurse -Depth 4 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName
Write-Output "CODE: $vs"
Write-Output "DEVENV: $devenv"
'''

stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps.strip().replace(chr(10), "; ")}"')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

print(content)

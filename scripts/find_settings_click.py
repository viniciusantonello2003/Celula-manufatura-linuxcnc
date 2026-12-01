import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = '''
Get-ChildItem -Path "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI" -Recurse -File | Select-String -Pattern "settings_clicked|settings_dialog" | Select-Object Path, LineNumber, Line
'''
stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps.strip()}"')
content = stdout.read().decode('utf-8', errors='replace')
client.close()

print(content)

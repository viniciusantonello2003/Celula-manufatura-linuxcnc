import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

ps = '''
Get-ChildItem -Path "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI" -Include "*.png", "*.jpg", "*.bmp" -Recurse | Select-Object FullName
'''
stdin, stdout, stderr = client.exec_command(f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{ps.strip()}"')
content = stdout.read().decode('cp1252', errors='replace')
client.close()

print(content)

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'cmd.exe /c start "" "C:\Users\Aluno\AppData\Local\Programs\Microsoft VS Code\Code.exe" "C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI"'
stdin, stdout, stderr = client.exec_command(cmd)
out = stdout.read().decode('cp1252', errors='replace')
err = stderr.read().decode('cp1252', errors='replace')
client.close()

print("STDOUT:", out)
print("STDERR:", err)

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'cd /d "C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI" && python -c "import PySide6, cv2, pyModbusTCP; print(\"ALL MODULES OK\")"'
stdin, stdout, stderr = client.exec_command(cmd)
out = stdout.read().decode('cp1252', errors='replace')
err = stderr.read().decode('cp1252', errors='replace')
client.close()

print("STDOUT:", out)
print("STDERR:", err)

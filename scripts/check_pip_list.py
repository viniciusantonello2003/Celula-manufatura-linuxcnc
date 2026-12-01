import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = client.exec_command(r'"C:\Users\Aluno\AppData\Local\Programs\Python\Python39\python.exe" -m pip list')
out = stdout.read().decode('cp1252', errors='replace')
client.close()

for line in out.splitlines():
    if any(k in line.lower() for k in ['cv2', 'opencv', 'pyside', 'pyqt', 'modbus']):
        print(line)

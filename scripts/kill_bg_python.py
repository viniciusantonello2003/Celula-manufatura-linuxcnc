import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

client.exec_command('taskkill /F /IM python.exe')
client.close()
print("KILLED BACKGROUND PYTHON PROCESSES")

import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

stdin, stdout, stderr = c.exec_command('type "C:\\TIA Projects\\export_out.log"')
print("LOG:", stdout.read().decode('latin-1')[:1000])
c.close()

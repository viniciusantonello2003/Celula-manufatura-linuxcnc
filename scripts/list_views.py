import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = c.open_sftp()
files = sftp.listdir('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/views')
print("Views files:", files)
c.close()

import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

cmd = r'''python -c "import os
for root, dirs, files in os.walk('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI'):
    for f in files:
        if f.endswith('.py'):
            p = os.path.join(root, f)
            with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                t = fp.read()
                if 'Sinais Modbus' in t or 'sinais modbus' in t.lower():
                    print('FOUND in:', p)
"'''
stdin, stdout, stderr = c.exec_command(cmd)
print("OUT:", stdout.read().decode('latin-1'))
c.close()

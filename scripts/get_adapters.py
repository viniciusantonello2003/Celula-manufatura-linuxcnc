import subprocess

cmd = r'''powershell -Command "Get-NetAdapter | Select-Object Name, InterfaceDescription, Status"'''
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

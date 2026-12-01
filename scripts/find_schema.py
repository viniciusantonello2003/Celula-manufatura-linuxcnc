import subprocess

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', r'powershell -Command "Get-ChildItem ''C:\Program Files (x86)\Siemens'' | Select-Object -ExpandProperty Name"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

import subprocess

script = r'''
Get-ChildItem -Path "C:\Program Files\Siemens\Automation\Portal V15\Bin" -Filter "*.xsd" | Select-Object -ExpandProperty Name
'''

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', f'powershell -Command "{script}"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

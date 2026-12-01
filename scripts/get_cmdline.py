import subprocess

script = r'''
Get-CimInstance Win32_Process -Filter "Name like '%Portal%'" | Select-Object ProcessId, CommandLine
'''

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', f'powershell -Command "{script}"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

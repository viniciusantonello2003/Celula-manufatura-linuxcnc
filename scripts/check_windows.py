import subprocess

script = r'''
Get-Process | Where-Object { $_.MainWindowTitle -ne "" } | Select-Object Id, ProcessName, MainWindowTitle
'''
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', f'powershell -Command "{script}"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

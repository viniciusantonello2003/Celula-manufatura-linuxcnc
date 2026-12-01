import subprocess

script = r'''
$files = Get-ChildItem -Path "C:\Program Files\Siemens\Automation\Portal V15" -Recurse -Filter "*.xml" -ErrorAction SilentlyContinue | Select-String -Pattern '<Part Name="Contact"' -List
$files | Select-Object -ExpandProperty Path -First 5
'''

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', f'powershell -Command "{script}"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

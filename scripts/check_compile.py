import subprocess

csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /reference:"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll" /out:"C:\TIA Projects\TiaAutomation.exe" "C:\TIA Projects\TiaAutomation.cs"'
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', csc], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print("CSC OUT:")
print(p.stdout.decode('cp1252', errors='ignore'))
print("CSC ERR:")
print(p.stderr.decode('cp1252', errors='ignore'))

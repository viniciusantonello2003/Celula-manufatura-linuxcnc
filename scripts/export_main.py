import subprocess
import time

subprocess.run(['scp', 'TiaAutomation.cs', 'ChefeLab@172.16.144.187:C:/TIA Projects/TiaAutomation.cs'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /reference:"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll" /out:"C:\TIA Projects\TiaAutomation.exe" "C:\TIA Projects\TiaAutomation.cs"'
subprocess.run(['ssh', 'ChefeLab@172.16.144.187', csc], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'schtasks /run /tn RunAuto'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(5)
p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'type "C:\\TIA Projects\\automation_out.log"'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(p.stdout.decode('cp1252', errors='ignore'))

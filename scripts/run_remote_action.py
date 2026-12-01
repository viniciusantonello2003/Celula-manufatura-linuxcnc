import subprocess
import time
import sys

def run_ssh(cmd):
    p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', cmd], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def run_scp(local_file, remote_file):
    p = subprocess.run(['scp', local_file, f'ChefeLab@172.16.144.187:{remote_file}'], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

if __name__ == '__main__':
    print("Enviando TiaAutomation.cs...")
    rc, out, err = run_scp('TiaAutomation.cs', 'C:/TIA Projects/TiaAutomation.cs')
    print("SCP rc:", rc)
    
    print("Compilando TiaAutomation.exe remotamente...")
    csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /reference:"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll" /out:"C:\TIA Projects\TiaAutomation.exe" "C:\TIA Projects\TiaAutomation.cs"'
    rc, out, err = run_ssh(csc)
    print("CSC out:", out)
    if err: print("CSC err:", err)
    
    print("Executando RunAuto...")
    run_ssh('schtasks /run /tn RunAuto')
    time.sleep(3)
    
    rc, out, err = run_ssh('type "C:\\TIA Projects\\automation_out.log"')
    print("LOG OUT:")
    print(out)

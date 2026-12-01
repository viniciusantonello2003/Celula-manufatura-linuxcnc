import subprocess
import time

def run_ssh(cmd):
    p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode('cp1252', errors='ignore'), p.stderr.decode('cp1252', errors='ignore')

def run_scp(local_file, remote_file):
    p = subprocess.run(['scp', local_file, f'ChefeLab@172.16.144.187:{remote_file}'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode('cp1252', errors='ignore'), p.stderr.decode('cp1252', errors='ignore')

if __name__ == '__main__':
    print("1. Enviando FB_Ladder_Visual_Celula.xml atualizado...")
    rc, out, err = run_scp('documentacao/Ladder/FB_Ladder_Visual_Celula.xml', 'C:/TIA Projects/PI 9 Vinicius/FB_Ladder_Visual_Celula.xml')
    print("SCP XML rc:", rc)
    
    print("2. Enviando TiaAutomation.cs...")
    rc, out, err = run_scp('TiaAutomation.cs', 'C:/TIA Projects/TiaAutomation.cs')
    print("SCP CS rc:", rc)
    
    print("3. Compilando TiaAutomation.exe...")
    csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /reference:"C:\Program Files\Siemens\Automation\Portal V15\PublicAPI\V15\Siemens.Engineering.dll" /out:"C:\TIA Projects\TiaAutomation.exe" "C:\TIA Projects\TiaAutomation.cs"'
    rc, out, err = run_ssh(csc)
    print("CSC out:", out)
    if err: print("CSC err:", err)
    
    print("4. Executando Task RunAuto...")
    run_ssh('schtasks /run /tn RunAuto')
    
    print("5. Aguardando execucao...")
    for i in range(5):
        time.sleep(2)
        rc, out, err = run_ssh('type "C:\\TIA Projects\\automation_out.log"')
        if "=== FIM DA EXECUCAO ===" in out:
            print(out)
            break
        elif "ERRO" in out:
            print(out)
            break
        print(f"Aguardando... ({i+1}/5)")
    else:
        rc, out, err = run_ssh('type "C:\\TIA Projects\\automation_out.log"')
        print("Final Log:")
        print(out)

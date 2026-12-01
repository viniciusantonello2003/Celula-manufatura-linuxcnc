import subprocess
import time
import sys

def run_ssh(cmd):
    p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode('cp1252', errors='ignore'), p.stderr.decode('cp1252', errors='ignore')

def run_scp(local_file, remote_file):
    p = subprocess.run(['scp', local_file, f'ChefeLab@172.16.144.187:{remote_file}'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode('cp1252', errors='ignore'), p.stderr.decode('cp1252', errors='ignore')

if __name__ == '__main__':
    rc, out, err = run_ssh('type "C:\\TIA Projects\\automation_out.log"')
    print("LOG OUT:")
    print(out)

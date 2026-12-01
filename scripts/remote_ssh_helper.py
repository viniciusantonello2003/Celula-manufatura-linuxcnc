import sys
import paramiko

def run_remote_powershell(command):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')
    
    # Run through powershell
    ps_cmd = f'powershell -NoProfile -ExecutionPolicy Bypass -Command "{command}"'
    stdin, stdout, stderr = client.exec_command(ps_cmd)
    
    out = stdout.read().decode('cp1252', errors='replace')
    err = stderr.read().decode('cp1252', errors='replace')
    client.close()
    
    if out:
        print(out)
    if err:
        print("STDERR:", err, file=sys.stderr)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        run_remote_powershell(" ".join(sys.argv[1:]))
    else:
        print("Usage: python remote_ssh_helper.py <powershell-command>")

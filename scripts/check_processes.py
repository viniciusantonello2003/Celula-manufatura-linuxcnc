import subprocess

p = subprocess.run(['ssh', 'ChefeLab@172.16.144.187', 'tasklist'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
text = p.stdout.decode('cp1252', errors='ignore')
for line in text.splitlines():
    if any(k in line.lower() for k in ['tia', 'siemens', 'portal', 'automation']):
        print(line)

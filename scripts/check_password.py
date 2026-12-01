import json

with open('config_remote_full.json', 'w') as out:
    pass

import paramiko
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
with sftp.open('C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/config/config.json', 'r') as f:
    cfg = json.load(f)
sftp.close()
client.close()

print("SYSTEM SECTION:")
print(json.dumps(cfg.get("system", {}), indent=2))

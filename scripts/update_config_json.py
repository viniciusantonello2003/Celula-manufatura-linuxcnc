import json
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
config_path = 'C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/config/config.json'

with sftp.open(config_path, 'r') as f:
    cfg = json.load(f)

print("ANTERIOR modbus.mode:", cfg.get("modbus", {}).get("mode"))

# Alterar para servidor
cfg["modbus"]["mode"] = "servidor"
cfg["modbus"]["port"] = 502
cfg["modbus"]["host"] = "0.0.0.0"

with sftp.open(config_path, 'w') as f:
    json.dump(cfg, f, indent=4, ensure_ascii=False)

print("ATUALIZADO modbus.mode:", cfg["modbus"]["mode"])
print("ATUALIZADO modbus.port:", cfg["modbus"]["port"])
print("ATUALIZADO modbus.host:", cfg["modbus"]["host"])

sftp.close()
client.close()

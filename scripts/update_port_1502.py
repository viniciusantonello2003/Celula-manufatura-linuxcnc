import json
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
config_path = 'C:/Users/Aluno/Documents/Sistema de visão/Sistema-de-visao-PI/config/config.json'

with sftp.open(config_path, 'r') as f:
    cfg = json.load(f)

cfg["modbus"]["port"] = 1502
cfg["modbus"]["mode"] = "servidor"
cfg["modbus"]["host"] = "0.0.0.0"

with sftp.open(config_path, 'w') as f:
    json.dump(cfg, f, indent=4, ensure_ascii=False)

print("PORTA MODBUS ATUALIZADA COM SUCESSO PARA:", cfg["modbus"]["port"])

# Atualiza também o BAT da área de trabalho
bat_path = 'C:/Users/Aluno/Desktop/INICIAR_SISTEMA_DE_VISAO.bat'
bat_content = '''@echo off
title Sistema de Visao - Inspecao de Flange (Modbus Servidor Porta 1502)
cd /d "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI"
echo ====================================================================
echo   INICIANDO SISTEMA DE VISAO E SERVIDOR MODBUS TCP (PORTA 1502)
echo ====================================================================
python main.py
if %errorlevel% neq 0 (
    echo.
    echo Ocorreu um erro na execucao.
    pause
)
'''
with sftp.open(bat_path, 'w') as f:
    f.write(bat_content)

sftp.close()
client.close()

import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('172.16.144.187', username='ChefeLab', password='pi9lam2')

sftp = client.open_sftp()
bat_path = 'C:/Users/Aluno/Desktop/INICIAR_SISTEMA_DE_VISAO.bat'
bat_content = '''@echo off
title Sistema de Visao - Inspecao de Flange (Modbus Servidor Porta 502)
cd /d "C:\\Users\\Aluno\\Documents\\Sistema de visão\\Sistema-de-visao-PI"
echo ====================================================================
echo   INICIANDO SISTEMA DE VISAO E SERVIDOR MODBUS TCP (PORTA 502)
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

print("DESKTOP BAT CREATED SUCCESSFULLY!")

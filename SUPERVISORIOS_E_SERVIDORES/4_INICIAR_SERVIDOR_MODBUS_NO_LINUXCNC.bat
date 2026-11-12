@echo off
title Iniciar Servidor de Comunicacao Modbus no LinuxCNC
cd /d "%~dp0\.."

echo =======================================================================
echo   INICIALIZADOR DO SERVIDOR DE COMUNICACAO (LINUXCNC ^<--^> CLP MESTRE)
echo =======================================================================
echo.
echo Alvo: Maquina Torno Denford Mirac PC (IP: 172.16.145.141)
echo Porta Modbus TCP: 1502
echo Script Remoto: /home/mirac/Área de trabalho/Denford_Mirac_PC/linuxcnc_modbus_slave.py
echo =======================================================================
echo.

echo [1/2] Testando conectividade com o computador do Torno (172.16.145.141)...
ping -n 1 -w 1500 172.16.145.141 >nul
if %errorlevel% neq 0 (
    echo.
    echo [AVISO] O computador do Torno (172.16.145.141) NAO respondeu ao ping!
    echo         - Verifique se o cabo de rede esta conectado no notebook.
    echo         - Verifique se a maquina do LinuxCNC esta ligada na rede do IFSC.
    echo.
    echo Deseja tentar conectar via SSH mesmo assim? (S/N)
    set /p resp="Opcao: "
    if /i not "%resp%"=="s" goto fim
)

echo [2/2] Conectando via SSH e inicializando o Servidor Modbus Slave...
echo.
echo Pressione Ctrl+C para encerrar o servidor remoto quando terminar.
echo =======================================================================
echo.

ssh -t mirac@172.16.145.141 "cd '/home/mirac/Área de trabalho/Denford_Mirac_PC' && python3 linuxcnc_modbus_slave.py"

:fim
echo.
pause

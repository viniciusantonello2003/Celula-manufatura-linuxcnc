@echo off
title Supervisorio Mestre Modbus TCP - Torno Mirac
cd /d "%~dp0"
cls
echo ========================================================
echo   SUPERVISORIO MESTRE MODBUS TCP (TORNO DENFORD MIRAC)
echo ========================================================
echo.
echo   Conectando ao LinuxCNC em 172.16.145.141:1502...
echo   Abrindo navegador em: http://localhost:8088
echo.
echo   [Para encerrar, basta fechar esta janela]
echo ========================================================
echo.

:: Abre o navegador padrao automaticamente
start http://localhost:8088

:: Executa o servidor Python
python supervisorio_mestre.py

pause

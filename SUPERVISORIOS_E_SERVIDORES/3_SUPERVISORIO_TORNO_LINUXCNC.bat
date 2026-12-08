@echo off
title Supervisorio Mestre Modbus TCP - Torno Mirac
cd /d "%~dp0\.."

:: Detecta executavel do Python
set "PYTHON_EXE=python"
where python >nul 2>nul
if %errorlevel% neq 0 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    )
)

echo =======================================================================
echo   SUPERVISORIO MESTRE MODBUS TCP (TORNO DENFORD MIRAC / LINUXCNC)
echo =======================================================================
echo.
echo   Conectando ao LinuxCNC em 172.16.145.141:1502...
echo   Abrindo navegador em: http://localhost:8088
echo.
echo   [Para encerrar, basta fechar esta janela]
echo =======================================================================
echo.

start "" "http://localhost:8088"
"%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre.py

pause

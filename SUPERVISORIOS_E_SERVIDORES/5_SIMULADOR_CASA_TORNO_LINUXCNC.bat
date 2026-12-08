@echo off
title Teste Local Torno Mirac LinuxCNC (Simulacao em Casa)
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
echo   INICIANDO SIMULADOR VIRTUAL LINUXCNC + SUPERVISORIO MESTRE
echo =======================================================================
echo.
echo 1. Abrindo Servidor Modbus Virtual do Torno Mirac (Porta 1502)...
start "Simulador Modbus Torno Mirac" cmd /k ""%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\simulador_linuxcnc_virtual.py"

timeout /t 2 /nobreak >nul

echo 2. Abrindo Supervisorio Mestre Torno em: http://localhost:8088
start "" "http://localhost:8088"
"%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre.py

pause

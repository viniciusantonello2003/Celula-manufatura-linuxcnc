@echo off
title Teste Local Twido & Robo ABB (Simulacao em Casa)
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
echo   INICIANDO SIMULADOR VIRTUAL TWIDO + SUPERVISORIO MESTRE
echo =======================================================================
echo.
echo 1. Abrindo Servidor Modbus Virtual do Twido ^& Robo (Porta 1502)...
start "Simulador Twido & Robo" cmd /k ""%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\simulador_twido_virtual.py"

timeout /t 2 /nobreak >nul

echo 2. Abrindo Supervisorio Mestre Web em: http://localhost:8089
start "" "http://localhost:8089"
"%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre_twido.py

pause

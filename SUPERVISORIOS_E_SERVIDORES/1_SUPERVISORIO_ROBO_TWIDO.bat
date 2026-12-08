@echo off
title Supervisorio Mestre Twido & Robo ABB (Bancada IFSC)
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
echo   SUPERVISORIO MESTRE - CLP TWIDO ^& ROBO ABB IRB 140
echo =======================================================================
echo.
echo Abrindo navegador em: http://localhost:8089
echo Utilize para conectar ao CLP Twido na bancada ou alterar IP no topo da tela.
echo [Para encerrar, basta fechar esta janela]
echo.

start "" "http://localhost:8089"
"%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre_twido.py

pause

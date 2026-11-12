@echo off
title Teste Local Twido & Robo ABB (Simulacao)
cd /d "%~dp0"

:: Detecta o executavel do Python
set "PYTHON_EXE=python"
where python >nul 2>nul
if %errorlevel% neq 0 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    )
)

echo ========================================================
echo   Iniciando Simulador Twido Virtual + Supervisorio Mestre
echo ========================================================
echo.

start "Simulador Twido & Robo" cmd /k ""%PYTHON_EXE%" simulador_twido_virtual.py"
timeout /t 2 /nobreak >nul

start "" "http://localhost:8089"
"%PYTHON_EXE%" supervisorio_mestre_twido.py

pause

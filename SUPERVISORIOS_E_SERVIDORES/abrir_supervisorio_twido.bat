@echo off
title Supervisorio Mestre Twido & Robo ABB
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
echo   Iniciando Supervisorio Mestre Twido & Robo ABB...
echo ========================================================
echo.

start "" "http://localhost:8089"
"%PYTHON_EXE%" supervisorio_mestre_twido.py

pause

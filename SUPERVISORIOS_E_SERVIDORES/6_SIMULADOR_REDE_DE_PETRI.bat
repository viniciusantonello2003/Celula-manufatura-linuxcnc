@echo off
title Servidor Simulador Rede de Petri - Celula IFSC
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
echo   INICIANDO SIMULADOR E VISUALIZADOR DA REDE DE PETRI (PORTA 8085)
echo =======================================================================
echo.
echo Abrindo navegador em: http://localhost:8085
echo [Para encerrar, basta fechar esta janela]
echo.

:: Verifica se o servidor já está ativo antes de tentar ligar duplicado
netstat -ano | findstr :8085 | findstr LISTENING >nul
if %ERRORLEVEL% NEQ 0 (
    start "" "http://localhost:8085"
    "%PYTHON_EXE%" "Denford_Mirac_PC\PetriNet\server_petri.py"
) else (
    start "" "http://localhost:8085"
    echo Servidor ja estava ativo na porta 8085. Navegador aberto!
    timeout /t 3
)
exit

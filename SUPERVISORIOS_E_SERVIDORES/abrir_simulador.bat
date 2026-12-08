@echo off
title Simulador da Rede de Petri - Celula IFSC
cd /d "%~dp0"

:: 1. Verifica se a porta 8085 ja esta ativa
netstat -ano | findstr :8085 | findstr LISTENING >nul
if %ERRORLEVEL% NEQ 0 (
    echo Iniciando servidor local da Rede de Petri...
    start /min python "%~dp0..\Denford_Mirac_PC\PetriNet\server_petri.py"
    timeout /t 1 /nobreak >nul
)

:: 2. Abre o navegador na versao mais recente
start "" "http://localhost:8085"

exit

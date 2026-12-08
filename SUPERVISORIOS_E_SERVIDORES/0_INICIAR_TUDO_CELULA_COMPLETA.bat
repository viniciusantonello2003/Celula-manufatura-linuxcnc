@echo off
title Central de Automacao - Iniciar Suite Completa da Celula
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
echo     CENTRAL DE COMANDO DA CELULA DE MANUFATURA - IFSC ^& LINUXCNC
echo =======================================================================
echo.
echo Iniciando todos os servidores e supervisórios da célula:
echo.
echo [1/3] Iniciando Servidor da Rede de Petri (Porta 8085)...
start "Servidor Petri" cmd /k ""%PYTHON_EXE%" "Denford_Mirac_PC\PetriNet\server_petri.py""
timeout /t 1 /nobreak >nul

echo [2/3] Iniciando Supervisorio Torno Mirac / LinuxCNC (Porta 8088)...
start "Supervisorio Torno Mirac" cmd /k ""%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre.py"
timeout /t 1 /nobreak >nul

echo [3/3] Iniciando Supervisorio Twido ^& Robo ABB (Porta 8089)...
start "Supervisorio Twido Robo" cmd /k ""%PYTHON_EXE%" SUPERVISORIOS_E_SERVIDORES\supervisorio_mestre_twido.py"
timeout /t 2 /nobreak >nul

echo.
echo Abrindo interfaces no navegador:
start "" "http://localhost:8085"
start "" "http://localhost:8088"
start "" "http://localhost:8089"

echo.
echo =======================================================================
echo   TODOS OS SERVIDORES ESTAO ATIVOS E RODANDO!
echo   Para encerrar qualquer servidor, basta fechar a janela correspondente.
echo =======================================================================
echo.
pause

@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo        INICIAR TRABALHO - GITHUB & GOOGLE DRIVE
echo ==========================================================
echo.

echo [1/3] Sincronizando com o Google Drive (Pasta Antigravity)...
powershell -ExecutionPolicy Bypass -File .\sync_drive.ps1 -Mode sync

echo.
echo [2/3] Baixando versoes mais recentes do GitHub...
git pull origin main

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Projeto atualizado com todas as mudancas do GitHub!
) else (
    echo [AVISO] Falha ao atualizar via Git. Verifique a conexao.
)
echo ==========================================================
echo.

echo [3/3] Verificando servidor local do Simulador de Petri...
netstat -ano | findstr :8085 >nul
if %ERRORLEVEL% NEQ 0 (
    echo Iniciando servidor em http://localhost:8085...
    start /b node Denford_Mirac_PC\PetriNet\server_petri.js >nul 2>&1
) else (
    echo Servidor do Simulador ja ativo na porta 8085.
)

echo.
echo ==========================================================
echo Pronto para comecar! Ambiente 100%% sincronizado.
echo ==========================================================
timeout /t 3 >nul

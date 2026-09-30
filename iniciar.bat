@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo        INICIAR TRABALHO - SINCRONIZANDO COM GITHUB
echo ==========================================================
echo.

echo Baixando versoes mais recentes do projeto...
git pull origin main

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Projeto atualizado com todas as mudancas do GitHub!
) else (
    echo [ERRO] Ocorreu uma falha ao atualizar. Verifique sua conexao ou login.
)
echo ==========================================================
echo.

echo Verificando servidor local do Simulador de Petri...
netstat -ano | findstr :8085 >nul
if %ERRORLEVEL% NEQ 0 (
    echo Iniciando servidor em http://localhost:8085...
    start /b node Denford_Mirac_PC\PetriNet\server_petri.js >nul 2>&1
) else (
    echo Servidor do Simulador ja ativo na porta 8085.
)

echo.
echo ==========================================================
echo Pronto para comecar! Bom trabalho.
echo ==========================================================
timeout /t 3 >nul

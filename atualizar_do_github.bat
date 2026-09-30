@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo Baixando atualizacoes do GitHub (IFSC / Remoto)
echo ==========================================================
echo.

git pull origin main

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Projeto atualizado com todas as mudancas!
) else (
    echo [ERRO] Ocorreu uma falha ao atualizar. Verifique sua conexao ou login.
)
echo ==========================================================
pause

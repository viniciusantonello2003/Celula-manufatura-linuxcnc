@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo        ENCERRAR TRABALHO - GOOGLE DRIVE & GITHUB
echo ==========================================================
echo.

echo [1/3] Sincronizando arquivos com o Google Drive (Pasta Antigravity)...
powershell -ExecutionPolicy Bypass -File .\sync_drive.ps1 -Mode sync

echo.
echo [2/3] Registrando alteracoes no Git...
git add .
set DATA_HORA=%DATE% %TIME%
git commit -m "update: sessao de trabalho salva em %DATA_HORA%"

echo.
echo [3/3] Enviando para o GitHub (branch main)...
git push origin main

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Tudo salvo no Google Drive e no GitHub com sucesso!
    echo Voce pode trocar de maquina ou desligar com total seguranca.
) else (
    echo [AVISO/ERRO] Verifique as mensagens acima.
)
echo ==========================================================
echo.
pause

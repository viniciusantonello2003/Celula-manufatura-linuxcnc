@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo Sincronizando Celula-manufatura-linuxcnc com GitHub
echo ==========================================================
echo.

git remote set-url origin https://github.com/viniciusantonello2003/Celula-manufatura-linuxcnc.git
echo [1/3] Enviando commit para a branch main no GitHub...
git push -u origin main

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [AVISO] O push direto foi recusado. Tentando integrar alteracoes remotas...
    git fetch origin
    git pull --rebase origin main --allow-unrelated-histories
    git push -u origin main
)

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Repositorio sincronizado com o GitHub!
) else (
    echo [ERRO] Ocorreu uma falha no upload. Verifique a mensagem acima.
)
echo ==========================================================
pause

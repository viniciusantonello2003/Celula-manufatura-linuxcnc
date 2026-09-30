@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo        ENCERRAR TRABALHO - SALVANDO TUDO NO GITHUB
echo ==========================================================
echo.

echo [1/3] Identificando alteracoes locais...
git status -s

echo.
echo [2/3] Adicionando e registrando alteracoes...
git add .
set DATA_HORA=%DATE% %TIME%
git commit -m "update: sessao de trabalho salva em %DATA_HORA%"

echo.
echo [3/3] Enviando para o GitHub (branch main)...
git push origin main

echo.
echo ==========================================================
if %ERRORLEVEL% EQU 0 (
    echo [SUCESSO] Tudo salvo e sincronizado com o GitHub com sucesso!
    echo Voce pode desligar o computador ou mudar de maquina com seguranca.
) else (
    echo [AVISO/ERRO] Verifique as mensagens acima.
)
echo ==========================================================
echo.
pause

@echo off
chcp 65001 >nul
title Supervisorio de Teste Ladder - Celula IFSC
cls
echo ===============================================================================
echo      SUPERVISORIO INTERATIVO DE TESTE E DEPURACAO DE CODIGO LADDER (IFSC)
echo ===============================================================================
echo.
echo Abrindo o Supervisorio Interativo no navegador padrao...
echo Arquivo: documentacao\Ladder\Supervisorio_Teste_Ladder.html
echo.
start "" "%~dp0..\documentacao\Ladder\Supervisorio_Teste_Ladder.html"
exit

@echo off
title Verificador e Depurador Ladder PI 4 - IFSC
cd /d "%~dp0..\.."

echo =======================================================================
echo   EXECUTANDO VERIFICADOR ESTATICO & LINTER DO LADDER (.RUNGS)
echo =======================================================================
echo.

python scripts\ladder\verificador_ladder_petri.py

echo.
echo =======================================================================
echo   Pressione qualquer tecla para fechar...
echo =======================================================================
pause >nul

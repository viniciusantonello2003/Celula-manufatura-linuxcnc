@echo off
title Conectar CNC (VNC - LinuxCNC)
cd /d "%~dp0\.."

echo =======================================================================
echo   CONEXAO VNC COM O MONITOR GRAFICO DO LINUXCNC (DENFORD MIRAC PC)
echo =======================================================================
echo IP: 172.16.145.141 : 5900 (Display :0)
echo Senha: miracpc
echo =======================================================================
echo.

if exist "C:\Program Files\TightVNC\tvnviewer.exe" (
    start "" "C:\Program Files\TightVNC\tvnviewer.exe" -host=172.16.145.141 -port=5900 -password=miracpc
) else (
    echo [AVISO] TightVNC nao encontrado em "C:\Program Files\TightVNC\tvnviewer.exe"
    echo Abrindo visualizador padrao...
    start "" vncviewer 172.16.145.141:5900
)

pause

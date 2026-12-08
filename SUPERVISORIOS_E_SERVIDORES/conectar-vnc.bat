@echo off
title Conectar CNC (VNC - LinuxCNC)
echo ========================================================
echo   Iniciando conexao VNC com a maquina Denford Mirac PC
echo   IP: 172.16.145.141 : 5900 (Display :0)
echo ========================================================
start "" "C:\Program Files\TightVNC\tvnviewer.exe" -host=172.16.145.141 -port=5900 -password=miracpc

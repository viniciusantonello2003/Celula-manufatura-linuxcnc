@echo off
title Abrir PIPE 2.5 - Petri Net Editor
set "PIPE_DIR=%~dp0..\..\..\PIPE2.5\pipe25_rc5"
if not exist "%PIPE_DIR%" (
    set "PIPE_DIR=C:\Users\PC_VINICIUS\Desktop\Mecatrônica 1.0\10° Semestre\PIPE2.5\pipe25_rc5"
)
cd /d "%PIPE_DIR%"
start "PIPE 2.5" java -cp ".;./lib/jpowergraph-0.2-common.jar;./lib/jpowergraph-0.2-swing.jar;./lib/powerswing-0.3.jar" RunGui
exit

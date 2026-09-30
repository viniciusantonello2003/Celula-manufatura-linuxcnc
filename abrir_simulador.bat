@echo off
start "" "http://localhost:8085"
if %ERRORLEVEL% NEQ 0 (
    start "" "%~dp0Denford_Mirac_PC\PetriNet\Visualizador_Simulador_Celula.html"
)
exit

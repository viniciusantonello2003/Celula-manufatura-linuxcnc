@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ======================================================================
echo  [ENCERRAR] SALVANDO ALTERACOES E FAZENDO UPLOAD PARA O GITHUB...
echo ======================================================================
echo.

:: Verificar se ha alteracoes pendentes
for /f "tokens=*" %%i in ('git status --porcelain') do (
    set HAS_CHANGES=1
)

if not defined HAS_CHANGES (
    echo  [INFO] Nenhuma alteracao pendente detectada no projeto.
    echo  Tudo ja esta salvo e sincronizado com o GitHub!
    echo ======================================================================
    exit /b 0
)

echo Alteracoes detectadas para envio:
git status --short
echo.

:: Definir mensagem de commit
set "COMMIT_MSG=%*"
if "%COMMIT_MSG%"=="" (
    set /p "COMMIT_MSG=Digite uma breve descricao do que voce fez (ou ENTER para data/hora): "
)

if "%COMMIT_MSG%"=="" (
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do (set MYDATE=%%a-%%b-%%c)
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do (set MYTIME=%%a:%%b)
    set "COMMIT_MSG=Sincronizacao automatica: !MYDATE! !MYTIME!"
)

echo.
echo [1/3] Preparando arquivos (git add)...
git add .

echo [2/3] Criando commit: "!COMMIT_MSG!"...
git commit -m "!COMMIT_MSG!"

echo [3/3] Enviando para o GitHub (git push origin main)...
git push origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ======================================================================
    echo  [SUCESSO] Todas as alteracoes foram enviadas com sucesso para o GitHub!
    echo  Sessao encerrada com seguranca.
    echo ======================================================================
    
    :: Backup opcional no Google Drive se conectado
    set "GDRIVE=G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity"
    if exist "!GDRIVE!" (
        echo [Backup Extra] Sincronizando arquivos no Google Drive...
        copy /y "Denford_Mirac_PC\PetriNet\Visualizador_Simulador_Celula.html" "!GDRIVE!\" >nul 2>&1
        copy /y "Denford_Mirac_PC\PetriNet\CelulaPI4.xml" "!GDRIVE!\" >nul 2>&1
        copy /y "Denford_Mirac_PC\PetriNet\server_petri.py" "!GDRIVE!\" >nul 2>&1
        copy /y "GEMINI.md" "!GDRIVE!\" >nul 2>&1
        echo  [OK] Copia de seguranca no Google Drive atualizada!
    )
) else (
    echo.
    echo ======================================================================
    echo  [ERRO] Falha ao enviar para o GitHub. Verifique conexao e credenciais.
    echo ======================================================================
)

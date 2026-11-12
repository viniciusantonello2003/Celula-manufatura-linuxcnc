@echo off
setlocal
cd /d "%~dp0"

:: Garantir que o git esteja no PATH mesmo se instalado apenas no LocalAppData ou ProgramFiles
where git >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    if exist "%LOCALAPPDATA%\Programs\Git\cmd" set "PATH=%LOCALAPPDATA%\Programs\Git\cmd;%PATH%"
    if exist "%ProgramFiles%\Git\cmd" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
    if exist "%ProgramFiles(x86)%\Git\cmd" set "PATH=%ProgramFiles(x86)%\Git\cmd;%PATH%"
)

echo ======================================================================
echo  [INICIAR] BAIXANDO VERSAO MAIS RECENTE DO GITHUB...
echo ======================================================================
echo.

git fetch origin main >nul 2>&1
git pull origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ======================================================================
    echo  [SUCESSO] Projeto 100%% atualizado com o GitHub!
    echo  Voce ja pode continuar os trabalhos na celula.
    echo ======================================================================
) else (
    echo.
    echo ======================================================================
    echo  [AVISO] Ocorreu uma inconsistencia ao atualizar.
    echo  Verifique sua conexao ou se ha alteracoes locais pendentes.
    echo ======================================================================
)

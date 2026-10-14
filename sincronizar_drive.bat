@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo    SINCRONIZANDO COM O GOOGLE DRIVE (PASTA ANTIGRAVITY)
echo ==========================================================
echo.

powershell -ExecutionPolicy Bypass -File .\sync_drive.ps1 -Mode sync

echo.
pause

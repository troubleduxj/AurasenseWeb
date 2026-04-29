@echo off
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0offline_verify.ps1" %*
exit /b %ERRORLEVEL%

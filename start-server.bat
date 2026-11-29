@echo off
title Xstraem Home Server (poort 8080)
cd /d "%~dp0"
echo ==========================================
echo   Xstraem IPTV - Home Server
echo   http://localhost:8080
echo ==========================================
echo.
echo Druk Ctrl+C om de server te stoppen.
echo.
python -m http.server 8080
pause

@echo off
rem Start de Xstraem webspeler op de achtergrond (poort 8080).
cd /d "%~dp0"
start /min python -m http.server 8080

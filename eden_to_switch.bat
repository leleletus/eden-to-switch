@echo off
rem Windows: double click / doble clic
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py -3
%PY% --version >nul 2>nul || (echo Python 3.9+ is needed / Hace falta Python 3.9 o posterior: https://www.python.org/downloads/ & pause & exit /b 1)
%PY% eden_to_switch.py %*
if "%~1"=="" pause

@echo off
REM Script para ejecutar POS Ferias en Windows
cd /d "%~dp0"
call venv\Scripts\activate.bat
python main.py
pause

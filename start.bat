@echo off
REM Demarrage de Voice Control PC
cd /d "%~dp0"

if not exist venv\Scripts\python.exe (
    echo [ERREUR] Environnement virtuel absent ou incomplet.
    echo Lancez install.bat d'abord ^(double-clic^), puis reessayez.
    pause
    exit /b 1
)

venv\Scripts\python.exe main.py
pause

@echo off
REM Demarrage de Voice Control PC
cd /d "%~dp0"

if not exist venv (
    echo [ERREUR] Environnement absent. Lancez install.bat d'abord.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
python main.py
pause

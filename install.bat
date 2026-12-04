@echo off
REM Installation de Voice Control PC (Windows)
REM Necessite Python 3.9+ installe et disponible dans le PATH.

cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou absent du PATH.
    echo Telechargez-le sur https://www.python.org/downloads/
    pause
    exit /b 1
)

if not exist venv (
    echo Creation de l'environnement virtuel...
    python -m venv venv
)

echo Installation des dependances (plusieurs minutes, Whisper inclus)...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Installation terminee. Lancez start.bat pour demarrer.
pause

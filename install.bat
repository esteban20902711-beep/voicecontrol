@echo off
REM Installation de Voice Control PC (Windows)
REM Necessite Python 3.9+ installe et disponible dans le PATH.

cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou absent du PATH.
    echo Telechargez-le sur https://www.python.org/downloads/
    echo ^(^A cocher : "Add Python to PATH" au moment de l'installation^)
    pause
    exit /b 1
)

if not exist venv\Scripts\python.exe (
    echo Creation de l'environnement virtuel...
    python -m venv venv
)

if not exist venv\Scripts\python.exe (
    echo [ERREUR] La creation de l'environnement virtuel a echoue.
    pause
    exit /b 1
)

echo Installation des dependances (plusieurs minutes, Whisper inclus)...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERREUR] L'installation des dependances a echoue. Verifiez votre connexion internet.
    pause
    exit /b 1
)

echo.
echo Installation terminee. Lancez start.bat pour demarrer.
pause

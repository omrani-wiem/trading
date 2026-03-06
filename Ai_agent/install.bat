@echo off
echo ================================================
echo  PLATEFORME DE TRADING - INSTALLATION
echo ================================================
echo.

REM Verification de Python
echo [1/6] Verification de Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERREUR: Python n'est pas installe!
    echo.
    echo Veuillez installer Python depuis: https://www.python.org/downloads/
    echo IMPORTANT: Cochez "Add Python to PATH" pendant l'installation
    pause
    exit /b 1
)
echo Python OK!
echo.

REM Installation des dependances backend
echo [2/6] Installation des dependances backend...
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERREUR: Installation des dependances backend echouee
    pause
    exit /b 1
)
cd ..
echo Backend OK!
echo.

REM Verification de Node.js
echo [3/6] Verification de Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERREUR: Node.js n'est pas installe!
    echo.
    echo Veuillez installer Node.js depuis: https://nodejs.org/
    pause
    exit /b 1
)
echo Node.js OK!
echo.

REM Installation des dependances frontend
echo [4/6] Installation des dependances frontend...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo ERREUR: Installation des dependances frontend echouee
    pause
    exit /b 1
)
cd ..
echo Frontend OK!
echo.

echo ================================================
echo  INSTALLATION TERMINEE AVEC SUCCES!
echo ================================================
echo.
echo Pour lancer la plateforme, executez: start.bat
echo.
pause

@echo off
title Plateforme de Trading - Lancement

echo ================================================
echo  PLATEFORME DE TRADING PRO
echo  Regulee AMF ^& FCA
echo ================================================
echo.
echo Demarrage des serveurs...
echo.

REM Lancer le backend dans une nouvelle fenetre avec l'environnement virtuel
start "Backend API (Port 8000)" cmd /k "cd /d "%~dp0" && .venv\Scripts\activate && cd backend && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

REM Attendre 3 secondes
timeout /t 3 /nobreak >nul

REM Lancer le frontend dans une nouvelle fenetre  
start "Frontend (Port 3000)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo ================================================
echo  SERVEURS DEMARRES!
echo ================================================
echo.
echo Backend API: http://localhost:8000
echo Documentation API: http://localhost:8000/docs
echo Frontend: http://localhost:3000
echo.
echo Les serveurs tournent dans des fenetres separees.
echo Fermez ces fenetres pour arreter les serveurs.
echo.
pause

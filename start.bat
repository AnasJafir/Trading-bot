@echo off
title Bot de Trading ICT
color 0A

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    Bot de Trading ICT                        ║
echo ║              Inner Circle Trader Analysis                    ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🚀 Démarrage du Bot de Trading ICT...
echo.

REM Vérification de Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou pas dans le PATH
    echo 💡 Installez Python depuis https://python.org
    pause
    exit /b 1
)

REM Vérification des dépendances
echo 📦 Vérification des dépendances...
python -c "import flask, pandas, numpy, requests, matplotlib, ta, ccxt, backtrader, yfinance, yaml" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Certaines dépendances sont manquantes
    echo 🔄 Installation automatique...
    python install.py
    if errorlevel 1 (
        echo ❌ Échec de l'installation
        pause
        exit /b 1
    )
)

REM Démarrage de l'application
echo ✅ Démarrage de l'application...
echo.
echo 🌐 L'interface web sera disponible sur: http://127.0.0.1:5000
echo ⏹️  Appuyez sur Ctrl+C pour arrêter l'application
echo.

python run.py

echo.
echo 👋 Application arrêtée
pause

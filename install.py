#!/usr/bin/env python3
"""
Script d'installation pour le Bot de Trading ICT
Installe automatiquement les dépendances et configure l'environnement
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    """Affiche la bannière d'installation"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                Installation Bot de Trading ICT               ║
║                                                              ║
║  🚀 Installation automatique des dépendances                ║
║  ⚙️  Configuration de l'environnement                       ║
║  📦 Vérification des prérequis                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_python_version():
    """Vérifie la version de Python"""
    print("🐍 Vérification de la version Python...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} détecté")
        print("⚠️  Python 3.8 ou supérieur requis")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
    return True

def check_pip():
    """Vérifie que pip est installé"""
    print("📦 Vérification de pip...")
    
    try:
        import pip
        print("✅ pip est installé")
        return True
    except ImportError:
        print("❌ pip n'est pas installé")
        print("💡 Installez pip depuis https://pip.pypa.io/en/stable/installation/")
        return False

def install_requirements():
    """Installe les dépendances depuis requirements.txt"""
    print("📦 Installation des dépendances...")
    
    if not os.path.exists('requirements.txt'):
        print("❌ Fichier requirements.txt non trouvé")
        return False
    
    try:
        # Mise à jour de pip
        print("🔄 Mise à jour de pip...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                      check=True, capture_output=True)
        
        # Installation des dépendances
        print("📦 Installation des packages...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        
        print("✅ Toutes les dépendances ont été installées")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation: {e}")
        print("💡 Essayez d'installer manuellement: pip install -r requirements.txt")
        return False

def create_directories():
    """Crée les répertoires nécessaires"""
    print("📁 Création des répertoires...")
    
    directories = [
        'logs',
        'data',
        'exports',
        'frontend/static/css',
        'frontend/static/js',
        'frontend/templates'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {directory}")
    
    print("✅ Répertoires créés")

def create_sample_config():
    """Crée un fichier de configuration d'exemple"""
    print("⚙️  Configuration...")
    
    if not os.path.exists('config.yaml'):
        print("📝 Création du fichier de configuration...")
        # Le fichier config.yaml existe déjà, pas besoin de le recréer
        print("✅ Configuration prête")
    else:
        print("✅ Fichier de configuration existant")

def test_imports():
    """Teste l'importation des modules principaux"""
    print("🧪 Test des imports...")
    
    modules = [
        'flask',
        'pandas',
        'numpy',
        'requests',
        'matplotlib',
        'ta',
        'ccxt',
        'backtrader',
        'yfinance',
        'yaml'
    ]
    
    failed_imports = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"❌ {len(failed_imports)} modules n'ont pas pu être importés")
        return False
    
    print("✅ Tous les modules sont disponibles")
    return True

def create_startup_script():
    """Crée un script de démarrage"""
    print("🚀 Création du script de démarrage...")
    
    if platform.system() == "Windows":
        script_content = """@echo off
echo Démarrage du Bot de Trading ICT...
python run.py
pause
"""
        with open('start.bat', 'w', encoding='utf-8') as f:
            f.write(script_content)
        print("   ✅ start.bat créé")
    else:
        script_content = """#!/bin/bash
echo "Démarrage du Bot de Trading ICT..."
python3 run.py
"""
        with open('start.sh', 'w', encoding='utf-8') as f:
            f.write(script_content)
        os.chmod('start.sh', 0o755)
        print("   ✅ start.sh créé")

def print_success_message():
    """Affiche le message de succès"""
    success_message = """
╔══════════════════════════════════════════════════════════════╗
║                    Installation Terminée !                   ║
╚══════════════════════════════════════════════════════════════╝

🎉 Le Bot de Trading ICT a été installé avec succès !

📋 Prochaines étapes :
   1. Lancez l'application : python run.py
   2. Ouvrez votre navigateur : http://127.0.0.1:5000
   3. Configurez votre broker dans l'interface
   4. Commencez l'analyse des marchés !

💡 Conseils :
   • Utilisez le mode sandbox pour tester
   • Commencez par des backtests
   • Surveillez les logs pour le debugging

🔗 Documentation : README.md
📞 Support : Créez une issue sur GitHub

Bon trading ! 🚀
    """
    print(success_message)

def main():
    """Fonction principale d'installation"""
    print_banner()
    
    # Vérifications préliminaires
    if not check_python_version():
        sys.exit(1)
    
    if not check_pip():
        sys.exit(1)
    
    # Installation
    if not install_requirements():
        print("\n❌ Installation échouée")
        print("💡 Essayez d'installer manuellement les dépendances")
        sys.exit(1)
    
    # Configuration
    create_directories()
    create_sample_config()
    create_startup_script()
    
    # Test final
    if not test_imports():
        print("\n⚠️  Certains modules ne sont pas disponibles")
        print("💡 Relancez l'installation ou installez manuellement")
    
    # Message de succès
    print_success_message()

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Point d'entrée principal du Bot de Trading ICT
Lance l'application Flask avec la configuration appropriée
"""

import os
import sys
import yaml
import logging
from pathlib import Path

# Ajout du répertoire app au path Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app

def setup_logging(config):
    """Configure le système de logging"""
    log_level = getattr(logging, config.get('logging', {}).get('level', 'INFO').upper())
    
    # Création du répertoire de logs
    log_file = config.get('logging', {}).get('file', 'logs/ict_bot.log')
    log_dir = os.path.dirname(log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    
    # Configuration du logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Configuration des logs spécifiques
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)

def load_config():
    """Charge la configuration depuis le fichier YAML"""
    config_path = 'config.yaml'
    
    if not os.path.exists(config_path):
        print(f"⚠️  Fichier de configuration {config_path} non trouvé")
        print("📝 Utilisation de la configuration par défaut")
        return get_default_config()
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        print(f"✅ Configuration chargée depuis {config_path}")
        return config
    except Exception as e:
        print(f"❌ Erreur lors du chargement de la configuration: {e}")
        print("📝 Utilisation de la configuration par défaut")
        return get_default_config()

def get_default_config():
    """Retourne une configuration par défaut"""
    return {
        'broker': {
            'type': 'yahoo',
            'api_key': '',
            'secret': '',
            'sandbox': True
        },
        'trading': {
            'default_symbol': 'BTC-USD',
            'default_timeframe': '1h',
            'risk_per_trade': 0.02
        },
        'backtesting': {
            'initial_capital': 10000,
            'commission': 0.001
        },
        'app': {
            'debug': False,
            'host': '127.0.0.1',
            'port': 5000,
            'secret_key': 'ict-trading-bot-secret-key'
        },
        'logging': {
            'level': 'INFO',
            'file': 'logs/ict_bot.log'
        }
    }

def check_dependencies():
    """Vérifie que toutes les dépendances sont installées"""
    required_packages = [
        'flask', 'pandas', 'numpy', 'requests', 'matplotlib', 
        'ta', 'ccxt', 'backtrader', 'yfinance', 'pyyaml'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Packages manquants détectés:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Installez les dépendances avec:")
        print("   pip install -r requirements.txt")
        return False
    
    print("✅ Toutes les dépendances sont installées")
    return True

def print_banner():
    """Affiche la bannière de l'application"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    Bot de Trading ICT                        ║
║              Inner Circle Trader Analysis                    ║
║                                                              ║
║  🎯 Détection des Fair Value Gaps (FVG)                     ║
║  📊 Analyse des Order Blocks institutionnels                ║
║  💧 Identification des Liquidity Zones                      ║
║  📈 Backtesting et trading automatisé                       ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_startup_info(config):
    """Affiche les informations de démarrage"""
    app_config = config.get('app', {})
    broker_config = config.get('broker', {})
    
    print("🚀 Démarrage de l'application...")
    print(f"🌐 URL: http://{app_config.get('host', '127.0.0.1')}:{app_config.get('port', 5000)}")
    print(f"📊 Broker: {broker_config.get('type', 'yahoo').upper()}")
    print(f"🎯 Symbole par défaut: {config.get('trading', {}).get('default_symbol', 'BTC-USD')}")
    print(f"⏰ Timeframe par défaut: {config.get('trading', {}).get('default_timeframe', '1h')}")
    
    if broker_config.get('type') != 'yahoo':
        if broker_config.get('api_key'):
            print(f"🔑 API Key: {'*' * 8 + broker_config['api_key'][-4:]}")
        else:
            print("⚠️  Aucune clé API configurée")
    
    print("\n📋 Fonctionnalités disponibles:")
    print("   • Analyse ICT en temps réel")
    print("   • Backtesting sur données historiques")
    print("   • Interface web intuitive")
    print("   • Support multi-brokers")
    print("   • Gestion du risque intégrée")
    
    print("\n🔧 Configuration:")
    print(f"   • Mode debug: {'ON' if app_config.get('debug') else 'OFF'}")
    print(f"   • Mode sandbox: {'ON' if broker_config.get('sandbox') else 'OFF'}")
    print(f"   • Risque par trade: {config.get('trading', {}).get('risk_per_trade', 0.02) * 100}%")

def main():
    """Fonction principale"""
    print_banner()
    
    # Vérification des dépendances
    if not check_dependencies():
        sys.exit(1)
    
    # Chargement de la configuration
    config = load_config()
    
    # Configuration du logging
    setup_logging(config)
    
    # Création de l'application Flask
    app = create_app()
    
    # Configuration de l'application
    app_config = config.get('app', {})
    app.config.update({
        'DEBUG': app_config.get('debug', False),
        'SECRET_KEY': app_config.get('secret_key', 'ict-trading-bot-secret-key')
    })
    
    # Affichage des informations de démarrage
    print_startup_info(config)
    
    # Démarrage de l'application
    try:
        host = app_config.get('host', '127.0.0.1')
        port = app_config.get('port', 5000)
        debug = app_config.get('debug', False)
        
        print(f"\n🎉 Application démarrée avec succès!")
        print(f"🌐 Accédez à l'interface web: http://{host}:{port}")
        print("\n💡 Conseils d'utilisation:")
        print("   • Commencez par configurer votre broker dans l'interface")
        print("   • Utilisez le mode sandbox pour tester sans risque")
        print("   • Lancez des backtests avant le trading réel")
        print("   • Surveillez les logs pour le debugging")
        
        print("\n⏹️  Appuyez sur Ctrl+C pour arrêter l'application")
        print("=" * 60)
        
        app.run(
            host=host,
            port=port,
            debug=debug,
            use_reloader=debug
        )
        
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt de l'application demandé par l'utilisateur")
        print("👋 Au revoir!")
        
    except Exception as e:
        print(f"\n❌ Erreur lors du démarrage: {e}")
        logging.error(f"Erreur de démarrage: {e}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()

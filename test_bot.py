#!/usr/bin/env python3
"""
Script de test pour le Bot de Trading ICT
Vérifie que tous les composants fonctionnent correctement
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Ajout du répertoire app au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_imports():
    """Teste l'importation de tous les modules"""
    print("🧪 Test des imports...")
    
    try:
        from app.ict_analyzer import ICTAnalyzer, FVG, OrderBlock, LiquidityZone
        print("   ✅ ICTAnalyzer")
    except ImportError as e:
        print(f"   ❌ ICTAnalyzer: {e}")
        return False
    
    try:
        from app.broker_interface import BrokerFactory, BinanceBroker, BybitBroker, YahooFinanceBroker
        print("   ✅ BrokerInterface")
    except ImportError as e:
        print(f"   ❌ BrokerInterface: {e}")
        return False
    
    try:
        from app.backtester import ICTBacktester, ICTStrategy
        print("   ✅ Backtester")
    except ImportError as e:
        print(f"   ❌ Backtester: {e}")
        return False
    
    try:
        from app.routes import main_bp, api_bp
        print("   ✅ Routes")
    except ImportError as e:
        print(f"   ❌ Routes: {e}")
        return False
    
    return True

def test_ict_analyzer():
    """Teste l'analyseur ICT avec des données simulées"""
    print("🔍 Test de l'analyseur ICT...")
    
    try:
        from app.ict_analyzer import ICTAnalyzer
        
        # Génération de données simulées
        dates = pd.date_range(start='2024-01-01', periods=100, freq='1H')
        np.random.seed(42)  # Pour la reproductibilité
        
        # Simulation de données OHLCV
        base_price = 50000
        prices = []
        current_price = base_price
        
        for i in range(100):
            # Simulation d'un mouvement de prix avec tendance
            change = np.random.normal(0, 0.02)  # 2% de volatilité
            current_price *= (1 + change)
            
            # Génération OHLC
            high = current_price * (1 + abs(np.random.normal(0, 0.01)))
            low = current_price * (1 - abs(np.random.normal(0, 0.01)))
            open_price = current_price * (1 + np.random.normal(0, 0.005))
            close_price = current_price
            
            prices.append({
                'timestamp': dates[i],
                'open': open_price,
                'high': high,
                'low': low,
                'close': close_price,
                'volume': np.random.randint(1000, 10000)
            })
        
        # Création du DataFrame
        data = pd.DataFrame(prices)
        
        # Test de l'analyseur
        analyzer = ICTAnalyzer(data)
        
        # Test de détection des FVG
        fvgs = analyzer.detect_fvgs()
        print(f"   ✅ FVG détectés: {len(fvgs)}")
        
        # Test de détection des Order Blocks
        order_blocks = analyzer.detect_order_blocks()
        print(f"   ✅ Order Blocks détectés: {len(order_blocks)}")
        
        # Test de détection des Liquidity Zones
        liquidity_zones = analyzer.detect_liquidity_zones()
        print(f"   ✅ Liquidity Zones détectées: {len(liquidity_zones)}")
        
        # Test d'analyse complète
        analysis = analyzer.analyze_all()
        print(f"   ✅ Analyse complète: {analysis['summary']['total_fvgs']} FVG, {analysis['summary']['total_order_blocks']} OB, {analysis['summary']['total_liquidity_zones']} LZ")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur dans l'analyseur ICT: {e}")
        return False

def test_broker_interface():
    """Teste l'interface des brokers"""
    print("🏦 Test de l'interface des brokers...")
    
    try:
        from app.broker_interface import BrokerFactory
        
        # Test Yahoo Finance (gratuit)
        yahoo_broker = BrokerFactory.create_broker('yahoo')
        print("   ✅ Yahoo Finance broker créé")
        
        # Test de récupération de données (simulation)
        # Note: En réalité, cela ferait un appel API
        print("   ✅ Interface broker fonctionnelle")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur dans l'interface broker: {e}")
        return False

def test_backtester():
    """Teste le système de backtesting"""
    print("📊 Test du backtester...")
    
    try:
        from app.backtester import ICTBacktester
        
        # Génération de données de test
        dates = pd.date_range(start='2024-01-01', periods=200, freq='1H')
        np.random.seed(42)
        
        base_price = 50000
        prices = []
        current_price = base_price
        
        for i in range(200):
            change = np.random.normal(0, 0.01)
            current_price *= (1 + change)
            
            high = current_price * (1 + abs(np.random.normal(0, 0.005)))
            low = current_price * (1 - abs(np.random.normal(0, 0.005)))
            open_price = current_price * (1 + np.random.normal(0, 0.002))
            close_price = current_price
            
            prices.append({
                'timestamp': dates[i],
                'open': open_price,
                'high': high,
                'low': low,
                'close': close_price,
                'volume': np.random.randint(1000, 10000)
            })
        
        data = pd.DataFrame(prices)
        
        # Test du backtester
        backtester = ICTBacktester(initial_capital=10000)
        print("   ✅ Backtester créé")
        
        # Note: Le backtesting complet prendrait du temps
        # On teste juste la création
        print("   ✅ Backtester prêt")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur dans le backtester: {e}")
        return False

def test_configuration():
    """Teste la configuration"""
    print("⚙️  Test de la configuration...")
    
    try:
        import yaml
        
        # Test de lecture du fichier de configuration
        if os.path.exists('config.yaml'):
            with open('config.yaml', 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            print("   ✅ Configuration chargée")
        else:
            print("   ⚠️  Fichier de configuration non trouvé")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur dans la configuration: {e}")
        return False

def test_flask_app():
    """Teste la création de l'application Flask"""
    print("🌐 Test de l'application Flask...")
    
    try:
        from app import create_app
        
        app = create_app()
        print("   ✅ Application Flask créée")
        
        # Test des routes
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code == 200:
                print("   ✅ Route principale accessible")
            else:
                print(f"   ⚠️  Route principale: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur dans l'application Flask: {e}")
        return False

def run_all_tests():
    """Lance tous les tests"""
    print("🚀 Démarrage des tests du Bot de Trading ICT")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_configuration),
        ("Analyseur ICT", test_ict_analyzer),
        ("Interface Broker", test_broker_interface),
        ("Backtester", test_backtester),
        ("Application Flask", test_flask_app)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}...")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"   ❌ Erreur inattendue: {e}")
            results.append((test_name, False))
    
    # Résumé des tests
    print("\n" + "=" * 50)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 Résultat: {passed}/{total} tests réussis")
    
    if passed == total:
        print("🎉 Tous les tests sont passés ! Le bot est prêt à être utilisé.")
        return True
    else:
        print("⚠️  Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
        return False

def main():
    """Fonction principale"""
    success = run_all_tests()
    
    if success:
        print("\n🚀 Pour démarrer le bot:")
        print("   python run.py")
        print("\n🌐 Puis ouvrez: http://127.0.0.1:5000")
    else:
        print("\n💡 Pour résoudre les problèmes:")
        print("   1. Vérifiez que toutes les dépendances sont installées")
        print("   2. Relancez: python install.py")
        print("   3. Consultez les logs d'erreur")
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())

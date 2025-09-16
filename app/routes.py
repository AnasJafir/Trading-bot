"""
Routes Flask pour l'API du bot de trading ICT
"""

from flask import Blueprint, request, jsonify, render_template
import pandas as pd
import yaml
import os
from datetime import datetime, timedelta
import json

from app.ict_analyzer import ICTAnalyzer
from app.broker_interface import BrokerFactory
from app.backtester import ICTBacktester

# Blueprints
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

# Configuration globale
config = {}
broker_instance = None

def load_config():
    """Charge la configuration depuis le fichier YAML"""
    global config
    config_path = 'config.yaml'
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    else:
        # Configuration par défaut
        config = {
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
            }
        }

def get_broker():
    """Retourne l'instance du broker configuré"""
    global broker_instance
    if broker_instance is None:
        broker_type = config.get('broker', {}).get('type', 'yahoo')
        broker_config = config.get('broker', {})
        
        try:
            broker_instance = BrokerFactory.create_broker(
                broker_type,
                api_key=broker_config.get('api_key', ''),
                secret=broker_config.get('secret', ''),
                sandbox=broker_config.get('sandbox', True)
            )
        except Exception as e:
            print(f"Erreur lors de l'initialisation du broker: {e}")
            broker_instance = BrokerFactory.create_broker('yahoo')
    
    return broker_instance

# Routes principales
@main_bp.route('/')
def index():
    """Page d'accueil"""
    return render_template('index.html')

@main_bp.route('/dashboard')
def dashboard():
    """Tableau de bord principal"""
    return render_template('dashboard.html')

@main_bp.route('/backtest')
def backtest_page():
    """Page de backtesting"""
    return render_template('backtest.html')

# Routes API
@api_bp.route('/config', methods=['GET'])
def get_config():
    """Récupère la configuration actuelle"""
    return jsonify(config)

@api_bp.route('/config', methods=['POST'])
def update_config():
    """Met à jour la configuration"""
    global config, broker_instance
    
    new_config = request.get_json()
    config.update(new_config)
    
    # Sauvegarde de la configuration
    with open('config.yaml', 'w', encoding='utf-8') as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    # Réinitialisation du broker
    broker_instance = None
    
    return jsonify({"status": "success", "message": "Configuration mise à jour"})

@api_bp.route('/brokers', methods=['GET'])
def get_available_brokers():
    """Retourne la liste des brokers disponibles"""
    return jsonify(BrokerFactory.get_available_brokers())

@api_bp.route('/data/<symbol>', methods=['GET'])
def get_market_data(symbol):
    """
    Récupère les données de marché pour un symbole
    
    Args:
        symbol: Symbole de trading (ex: BTC-USD, ETH-USD)
    """
    try:
        timeframe = request.args.get('timeframe', '1h')
        limit = int(request.args.get('limit', 1000))
        
        broker = get_broker()
        data = broker.get_historical_data(symbol, timeframe, limit)
        
        if data.empty:
            return jsonify({"error": "Aucune donnée trouvée"}), 404
        
        # Conversion en format JSON
        data_json = data.to_dict('records')
        
        return jsonify({
            "symbol": symbol,
            "timeframe": timeframe,
            "data": data_json,
            "count": len(data_json)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/analyze/<symbol>', methods=['GET'])
def analyze_symbol(symbol):
    """
    Analyse un symbole avec les concepts ICT
    
    Args:
        symbol: Symbole de trading
    """
    try:
        timeframe = request.args.get('timeframe', '1h')
        limit = int(request.args.get('limit', 1000))
        
        # Récupération des données
        broker = get_broker()
        data = broker.get_historical_data(symbol, timeframe, limit)
        
        if data.empty:
            return jsonify({"error": "Aucune donnée trouvée"}), 404
        
        # Analyse ICT
        analyzer = ICTAnalyzer(data)
        analysis = analyzer.analyze_all()
        
        return jsonify({
            "symbol": symbol,
            "timeframe": timeframe,
            "analysis": analysis,
            "data_points": len(data)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/backtest', methods=['POST'])
def run_backtest():
    """
    Lance un backtesting
    
    Body JSON:
    {
        "symbol": "BTC-USD",
        "timeframe": "1h",
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "strategy_params": {...}
    }
    """
    try:
        data = request.get_json()
        
        symbol = data.get('symbol', 'BTC-USD')
        timeframe = data.get('timeframe', '1h')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        strategy_params = data.get('strategy_params', {})
        
        # Récupération des données
        broker = get_broker()
        market_data = broker.get_historical_data(symbol, timeframe, 5000)
        
        if market_data.empty:
            return jsonify({"error": "Aucune donnée trouvée"}), 404
        
        # Filtrage par dates si spécifiées
        if start_date:
            market_data = market_data[market_data['timestamp'] >= start_date]
        if end_date:
            market_data = market_data[market_data['timestamp'] <= end_date]
        
        if market_data.empty:
            return jsonify({"error": "Aucune donnée dans la période spécifiée"}), 404
        
        # Configuration du backtester
        initial_capital = config.get('backtesting', {}).get('initial_capital', 10000)
        backtester = ICTBacktester(initial_capital)
        
        # Exécution du backtesting
        results = backtester.run_backtest(market_data, strategy_params)
        
        return jsonify({
            "symbol": symbol,
            "timeframe": timeframe,
            "period": {
                "start": market_data['timestamp'].min().isoformat(),
                "end": market_data['timestamp'].max().isoformat()
            },
            "results": results
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/signals/<symbol>', methods=['GET'])
def get_trading_signals(symbol):
    """
    Génère des signaux de trading pour un symbole
    
    Args:
        symbol: Symbole de trading
    """
    try:
        timeframe = request.args.get('timeframe', '1h')
        limit = int(request.args.get('limit', 100))
        
        # Récupération des données
        broker = get_broker()
        data = broker.get_historical_data(symbol, timeframe, limit)
        
        if data.empty:
            return jsonify({"error": "Aucune donnée trouvée"}), 404
        
        # Analyse ICT
        analyzer = ICTAnalyzer(data)
        analysis = analyzer.analyze_all()
        
        # Génération des signaux
        signals = []
        current_price = data.iloc[-1]['close']
        
        # Signaux basés sur les FVG
        for fvg in analysis['fvgs']:
            if not fvg['tested'] and fvg['low'] <= current_price <= fvg['high']:
                signal = {
                    'type': 'FVG',
                    'direction': fvg['type'],
                    'strength': fvg['strength'],
                    'price_level': fvg['high'] if fvg['type'] == 'bullish' else fvg['low'],
                    'current_price': current_price,
                    'timestamp': datetime.now().isoformat()
                }
                signals.append(signal)
        
        # Signaux basés sur les Order Blocks
        for ob in analysis['order_blocks']:
            if not ob['tested'] and ob['low'] <= current_price <= ob['high']:
                signal = {
                    'type': 'OrderBlock',
                    'direction': ob['type'],
                    'strength': ob['strength'],
                    'price_level': ob['high'] if ob['type'] == 'bullish' else ob['low'],
                    'current_price': current_price,
                    'timestamp': datetime.now().isoformat()
                }
                signals.append(signal)
        
        # Signaux basés sur les Liquidity Zones
        for lz in analysis['liquidity_zones']:
            if not lz['tested'] and abs(current_price - lz['price']) <= current_price * 0.001:
                signal = {
                    'type': 'LiquidityZone',
                    'direction': 'bullish' if lz['type'] == 'equal_lows' else 'bearish',
                    'strength': lz['strength'],
                    'price_level': lz['price'],
                    'current_price': current_price,
                    'timestamp': datetime.now().isoformat()
                }
                signals.append(signal)
        
        return jsonify({
            "symbol": symbol,
            "timeframe": timeframe,
            "current_price": current_price,
            "signals": signals,
            "analysis_summary": analysis['summary']
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/account/balance', methods=['GET'])
def get_account_balance():
    """Récupère le solde du compte"""
    try:
        broker = get_broker()
        balance = broker.get_account_balance()
        
        if 'error' in balance:
            return jsonify({"error": balance['error']}), 400
        
        return jsonify(balance)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/orders', methods=['GET'])
def get_orders():
    """Récupère les ordres ouverts"""
    try:
        broker = get_broker()
        orders = broker.get_open_orders()
        
        return jsonify({"orders": orders})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/orders', methods=['POST'])
def place_order():
    """
    Place un ordre de trading
    
    Body JSON:
    {
        "symbol": "BTC-USD",
        "side": "buy",
        "amount": 0.1,
        "price": 50000
    }
    """
    try:
        data = request.get_json()
        
        symbol = data.get('symbol')
        side = data.get('side')
        amount = data.get('amount')
        price = data.get('price')
        
        if not all([symbol, side, amount]):
            return jsonify({"error": "Paramètres manquants"}), 400
        
        broker = get_broker()
        order = broker.place_order(symbol, side, amount, price)
        
        if 'error' in order:
            return jsonify({"error": order['error']}), 400
        
        return jsonify(order)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/orders/<order_id>', methods=['DELETE'])
def cancel_order(order_id):
    """Annule un ordre"""
    try:
        broker = get_broker()
        success = broker.cancel_order(order_id)
        
        if success:
            return jsonify({"status": "success", "message": "Ordre annulé"})
        else:
            return jsonify({"error": "Impossible d'annuler l'ordre"}), 400
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Initialisation de la configuration au démarrage
load_config()

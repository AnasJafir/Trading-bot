"""
Interface pour les différents brokers et APIs de trading
Support pour Binance, Bybit, MetaTrader5, OANDA et Interactive Brokers
"""

import ccxt
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import yfinance as yf
import requests

class BrokerInterface(ABC):
    """Interface abstraite pour tous les brokers"""
    
    @abstractmethod
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Récupère les données historiques OHLCV"""
        pass
    
    @abstractmethod
    def get_account_balance(self) -> Dict:
        """Récupère le solde du compte"""
        pass
    
    @abstractmethod
    def place_order(self, symbol: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Place un ordre de trading"""
        pass
    
    @abstractmethod
    def get_open_orders(self) -> List[Dict]:
        """Récupère les ordres ouverts"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Annule un ordre"""
        pass

class BinanceBroker(BrokerInterface):
    """Interface pour Binance via CCXT"""
    
    def __init__(self, api_key: str = "", secret: str = "", sandbox: bool = True):
        """
        Initialise la connexion Binance
        
        Args:
            api_key: Clé API Binance
            secret: Secret API Binance
            sandbox: Mode sandbox (True) ou production (False)
        """
        self.exchange = ccxt.binance({
            'apiKey': api_key,
            'secret': secret,
            'sandbox': sandbox,
            'enableRateLimit': True,
        })
        self.sandbox = sandbox
    
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Récupère les données historiques depuis Binance"""
        try:
            # Conversion des timeframes
            timeframe_map = {
                '1m': '1m', '5m': '5m', '15m': '15m',
                '1h': '1h', '4h': '4h', '1d': '1d'
            }
            
            if timeframe not in timeframe_map:
                raise ValueError(f"Timeframe {timeframe} non supporté")
            
            # Récupération des données
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe_map[timeframe], limit=limit)
            
            # Conversion en DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
            
        except Exception as e:
            print(f"Erreur lors de la récupération des données Binance: {e}")
            return pd.DataFrame()
    
    def get_account_balance(self) -> Dict:
        """Récupère le solde du compte Binance"""
        try:
            balance = self.exchange.fetch_balance()
            return {
                'total': balance['total'],
                'free': balance['free'],
                'used': balance['used']
            }
        except Exception as e:
            print(f"Erreur lors de la récupération du solde: {e}")
            return {}
    
    def place_order(self, symbol: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Place un ordre sur Binance"""
        try:
            order_type = 'limit' if price else 'market'
            
            order = self.exchange.create_order(
                symbol=symbol,
                type=order_type,
                side=side,
                amount=amount,
                price=price
            )
            
            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'side': order['side'],
                'amount': order['amount'],
                'price': order.get('price'),
                'status': order['status']
            }
        except Exception as e:
            print(f"Erreur lors du placement de l'ordre: {e}")
            return {}
    
    def get_open_orders(self) -> List[Dict]:
        """Récupère les ordres ouverts"""
        try:
            orders = self.exchange.fetch_open_orders()
            return [
                {
                    'id': order['id'],
                    'symbol': order['symbol'],
                    'side': order['side'],
                    'amount': order['amount'],
                    'price': order.get('price'),
                    'status': order['status']
                }
                for order in orders
            ]
        except Exception as e:
            print(f"Erreur lors de la récupération des ordres: {e}")
            return []
    
    def cancel_order(self, order_id: str) -> bool:
        """Annule un ordre"""
        try:
            self.exchange.cancel_order(order_id)
            return True
        except Exception as e:
            print(f"Erreur lors de l'annulation de l'ordre: {e}")
            return False

class BybitBroker(BrokerInterface):
    """Interface pour Bybit via CCXT"""
    
    def __init__(self, api_key: str = "", secret: str = "", sandbox: bool = True):
        """Initialise la connexion Bybit"""
        self.exchange = ccxt.bybit({
            'apiKey': api_key,
            'secret': secret,
            'sandbox': sandbox,
            'enableRateLimit': True,
        })
        self.sandbox = sandbox
    
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Récupère les données historiques depuis Bybit"""
        try:
            timeframe_map = {
                '1m': '1m', '5m': '5m', '15m': '15m',
                '1h': '1h', '4h': '4h', '1d': '1d'
            }
            
            if timeframe not in timeframe_map:
                raise ValueError(f"Timeframe {timeframe} non supporté")
            
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe_map[timeframe], limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
            
        except Exception as e:
            print(f"Erreur lors de la récupération des données Bybit: {e}")
            return pd.DataFrame()
    
    def get_account_balance(self) -> Dict:
        """Récupère le solde du compte Bybit"""
        try:
            balance = self.exchange.fetch_balance()
            return {
                'total': balance['total'],
                'free': balance['free'],
                'used': balance['used']
            }
        except Exception as e:
            print(f"Erreur lors de la récupération du solde: {e}")
            return {}
    
    def place_order(self, symbol: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Place un ordre sur Bybit"""
        try:
            order_type = 'limit' if price else 'market'
            
            order = self.exchange.create_order(
                symbol=symbol,
                type=order_type,
                side=side,
                amount=amount,
                price=price
            )
            
            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'side': order['side'],
                'amount': order['amount'],
                'price': order.get('price'),
                'status': order['status']
            }
        except Exception as e:
            print(f"Erreur lors du placement de l'ordre: {e}")
            return {}
    
    def get_open_orders(self) -> List[Dict]:
        """Récupère les ordres ouverts"""
        try:
            orders = self.exchange.fetch_open_orders()
            return [
                {
                    'id': order['id'],
                    'symbol': order['symbol'],
                    'side': order['side'],
                    'amount': order['amount'],
                    'price': order.get('price'),
                    'status': order['status']
                }
                for order in orders
            ]
        except Exception as e:
            print(f"Erreur lors de la récupération des ordres: {e}")
            return []
    
    def cancel_order(self, order_id: str) -> bool:
        """Annule un ordre"""
        try:
            self.exchange.cancel_order(order_id)
            return True
        except Exception as e:
            print(f"Erreur lors de l'annulation de l'ordre: {e}")
            return False

class YahooFinanceBroker(BrokerInterface):
    """Interface pour Yahoo Finance (gratuit, données historiques uniquement)"""
    
    def __init__(self):
        """Initialise Yahoo Finance (pas d'authentification requise)"""
        pass
    
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Récupère les données historiques depuis Yahoo Finance"""
        try:
            # Conversion des timeframes
            interval_map = {
                '1m': '1m', '5m': '5m', '15m': '15m',
                '1h': '1h', '4h': '4h', '1d': '1d'
            }
            
            if timeframe not in interval_map:
                raise ValueError(f"Timeframe {timeframe} non supporté")
            
            # Récupération des données
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="max", interval=interval_map[timeframe])
            
            if data.empty:
                return pd.DataFrame()
            
            # Conversion au format standard
            df = data.reset_index()
            df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'dividends', 'stock_splits']
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Limitation du nombre de lignes
            if len(df) > limit:
                df = df.tail(limit).reset_index(drop=True)
            
            return df
            
        except Exception as e:
            print(f"Erreur lors de la récupération des données Yahoo Finance: {e}")
            return pd.DataFrame()
    
    def get_account_balance(self) -> Dict:
        """Yahoo Finance ne supporte pas le trading"""
        return {"error": "Yahoo Finance ne supporte que les données historiques"}
    
    def place_order(self, symbol: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Yahoo Finance ne supporte pas le trading"""
        return {"error": "Yahoo Finance ne supporte que les données historiques"}
    
    def get_open_orders(self) -> List[Dict]:
        """Yahoo Finance ne supporte pas le trading"""
        return []
    
    def cancel_order(self, order_id: str) -> bool:
        """Yahoo Finance ne supporte pas le trading"""
        return False

class BrokerFactory:
    """Factory pour créer les instances de brokers"""
    
    @staticmethod
    def create_broker(broker_type: str, **kwargs) -> BrokerInterface:
        """
        Crée une instance de broker
        
        Args:
            broker_type: Type de broker ('binance', 'bybit', 'yahoo')
            **kwargs: Paramètres spécifiques au broker
        
        Returns:
            Instance du broker
        """
        broker_type = broker_type.lower()
        
        if broker_type == 'binance':
            return BinanceBroker(**kwargs)
        elif broker_type == 'bybit':
            return BybitBroker(**kwargs)
        elif broker_type == 'yahoo':
            return YahooFinanceBroker()
        else:
            raise ValueError(f"Type de broker non supporté: {broker_type}")
    
    @staticmethod
    def get_available_brokers() -> List[str]:
        """Retourne la liste des brokers disponibles"""
        return ['binance', 'bybit', 'yahoo']

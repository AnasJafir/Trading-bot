"""
Système de backtesting utilisant Backtrader
Permet de tester les stratégies ICT sur des données historiques
"""

import backtrader as bt
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

from app.ict_analyzer import ICTAnalyzer, FVG, OrderBlock, LiquidityZone

class ICTStrategy(bt.Strategy):
    """Stratégie de trading basée sur les concepts ICT"""
    
    params = (
        ('fvg_enabled', True),
        ('order_block_enabled', True),
        ('liquidity_zone_enabled', True),
        ('min_fvg_strength', 0.3),
        ('min_ob_strength', 0.5),
        ('min_lz_strength', 0.4),
        ('risk_per_trade', 0.02),  # 2% du capital par trade
        ('stop_loss_atr_multiplier', 2.0),
        ('take_profit_atr_multiplier', 3.0),
    )
    
    def __init__(self):
        """Initialise la stratégie"""
        # Indicateurs de base
        self.atr = bt.indicators.ATR(period=14)
        self.ema20 = bt.indicators.EMA(period=20)
        self.ema50 = bt.indicators.EMA(period=50)
        
        # Variables de trading
        self.order = None
        self.buy_price = None
        self.buy_comm = None
        self.sell_price = None
        self.sell_comm = None
        
        # Analyseur ICT
        self.ict_analyzer = None
        self.current_patterns = {
            'fvgs': [],
            'order_blocks': [],
            'liquidity_zones': []
        }
        
        # Compteurs de performance
        self.trade_count = 0
        self.win_count = 0
        self.loss_count = 0
        
    def log(self, txt, dt=None):
        """Fonction de logging"""
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()}: {txt}')
    
    def notify_order(self, order):
        """Gestion des notifications d'ordre"""
        if order.status in [order.Submitted, order.Accepted]:
            return
        
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'ACHAT EXÉCUTÉ - Prix: {order.executed.price:.2f}, '
                        f'Coût: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}')
                self.buy_price = order.executed.price
                self.buy_comm = order.executed.comm
            else:
                self.log(f'VENTE EXÉCUTÉE - Prix: {order.executed.price:.2f}, '
                        f'Coût: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}')
                self.sell_price = order.executed.price
                self.sell_comm = order.executed.comm
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Ordre annulé/marginal/rejeté')
        
        self.order = None
    
    def notify_trade(self, trade):
        """Gestion des notifications de trade"""
        if not trade.isclosed:
            return
        
        self.trade_count += 1
        if trade.pnl > 0:
            self.win_count += 1
        else:
            self.loss_count += 1
        
        self.log(f'TRADE FERMÉ - Profit: {trade.pnl:.2f}, Net: {trade.pnlcomm:.2f}')
    
    def next(self):
        """Logique principale de la stratégie - appelée à chaque barre"""
        # Mise à jour de l'analyseur ICT si nécessaire
        self._update_ict_analysis()
        
        # Vérification des signaux de trading
        if not self.position:
            self._check_entry_signals()
        else:
            self._check_exit_signals()
    
    def _update_ict_analysis(self):
        """Met à jour l'analyse ICT avec les données récentes"""
        # Récupération des 100 dernières barres pour l'analyse
        lookback = min(100, len(self.data))
        recent_data = []
        
        for i in range(lookback):
            bar_data = {
                'timestamp': self.data.datetime.datetime(-lookback + i),
                'open': self.data.open[-lookback + i],
                'high': self.data.high[-lookback + i],
                'low': self.data.low[-lookback + i],
                'close': self.data.close[-lookback + i],
                'volume': self.data.volume[-lookback + i]
            }
            recent_data.append(bar_data)
        
        if len(recent_data) >= 20:  # Minimum pour l'analyse
            df = pd.DataFrame(recent_data)
            self.ict_analyzer = ICTAnalyzer(df)
            
            # Détection des patterns
            if self.params.fvg_enabled:
                fvgs = self.ict_analyzer.detect_fvgs()
                self.current_patterns['fvgs'] = [fvg for fvg in fvgs if fvg.strength >= self.params.min_fvg_strength]
            
            if self.params.order_block_enabled:
                order_blocks = self.ict_analyzer.detect_order_blocks()
                self.current_patterns['order_blocks'] = [ob for ob in order_blocks if ob.strength >= self.params.min_ob_strength]
            
            if self.params.liquidity_zone_enabled:
                liquidity_zones = self.ict_analyzer.detect_liquidity_zones()
                self.current_patterns['liquidity_zones'] = [lz for lz in liquidity_zones if lz.strength >= self.params.min_lz_strength]
    
    def _check_entry_signals(self):
        """Vérifie les signaux d'entrée"""
        current_price = self.data.close[0]
        current_high = self.data.high[0]
        current_low = self.data.low[0]
        
        # Signal d'achat
        if self._check_bullish_signals(current_price, current_high, current_low):
            self._enter_long()
        
        # Signal de vente
        elif self._check_bearish_signals(current_price, current_high, current_low):
            self._enter_short()
    
    def _check_bullish_signals(self, price: float, high: float, low: float) -> bool:
        """Vérifie les signaux haussiers"""
        # Vérification des FVG bullish
        if self.params.fvg_enabled:
            for fvg in self.current_patterns['fvgs']:
                if (fvg.fvg_type == 'bullish' and 
                    fvg.low <= price <= fvg.high and
                    not fvg.tested):
                    return True
        
        # Vérification des Order Blocks bullish
        if self.params.order_block_enabled:
            for ob in self.current_patterns['order_blocks']:
                if (ob.ob_type == 'bullish' and 
                    ob.low <= price <= ob.high and
                    not ob.tested):
                    return True
        
        # Vérification des Liquidity Zones (equal lows)
        if self.params.liquidity_zone_enabled:
            for lz in self.current_patterns['liquidity_zones']:
                if (lz.zone_type == 'equal_lows' and 
                    abs(price - lz.price) <= price * 0.001):  # 0.1% de tolérance
                    return True
        
        return False
    
    def _check_bearish_signals(self, price: float, high: float, low: float) -> bool:
        """Vérifie les signaux baissiers"""
        # Vérification des FVG bearish
        if self.params.fvg_enabled:
            for fvg in self.current_patterns['fvgs']:
                if (fvg.fvg_type == 'bearish' and 
                    fvg.low <= price <= fvg.high and
                    not fvg.tested):
                    return True
        
        # Vérification des Order Blocks bearish
        if self.params.order_block_enabled:
            for ob in self.current_patterns['order_blocks']:
                if (ob.ob_type == 'bearish' and 
                    ob.low <= price <= ob.high and
                    not ob.tested):
                    return True
        
        # Vérification des Liquidity Zones (equal highs)
        if self.params.liquidity_zone_enabled:
            for lz in self.current_patterns['liquidity_zones']:
                if (lz.zone_type == 'equal_highs' and 
                    abs(price - lz.price) <= price * 0.001):  # 0.1% de tolérance
                    return True
        
        return False
    
    def _enter_long(self):
        """Entre en position longue"""
        if self.order:
            return
        
        # Calcul de la taille de position basée sur le risque
        risk_amount = self.broker.getvalue() * self.params.risk_per_trade
        stop_loss_distance = self.atr[0] * self.params.stop_loss_atr_multiplier
        position_size = risk_amount / stop_loss_distance
        
        # Limitation de la taille de position
        max_position = self.broker.getvalue() * 0.95 / self.data.close[0]
        position_size = min(position_size, max_position)
        
        self.log(f'Signal d\'ACHAT - Taille: {position_size:.2f}')
        self.order = self.buy(size=position_size)
    
    def _enter_short(self):
        """Entre en position courte"""
        if self.order:
            return
        
        # Calcul de la taille de position basée sur le risque
        risk_amount = self.broker.getvalue() * self.params.risk_per_trade
        stop_loss_distance = self.atr[0] * self.params.stop_loss_atr_multiplier
        position_size = risk_amount / stop_loss_distance
        
        # Limitation de la taille de position
        max_position = self.broker.getvalue() * 0.95 / self.data.close[0]
        position_size = min(position_size, max_position)
        
        self.log(f'Signal de VENTE - Taille: {position_size:.2f}')
        self.order = self.sell(size=position_size)
    
    def _check_exit_signals(self):
        """Vérifie les signaux de sortie"""
        if not self.position:
            return
        
        current_price = self.data.close[0]
        
        # Stop Loss et Take Profit basés sur ATR
        if self.position.size > 0:  # Position longue
            stop_loss = self.buy_price - (self.atr[0] * self.params.stop_loss_atr_multiplier)
            take_profit = self.buy_price + (self.atr[0] * self.params.take_profit_atr_multiplier)
            
            if current_price <= stop_loss or current_price >= take_profit:
                self.log(f'Sortie position longue - Prix: {current_price:.2f}')
                self.order = self.sell()
        
        elif self.position.size < 0:  # Position courte
            stop_loss = self.sell_price + (self.atr[0] * self.params.stop_loss_atr_multiplier)
            take_profit = self.sell_price - (self.atr[0] * self.params.take_profit_atr_multiplier)
            
            if current_price >= stop_loss or current_price <= take_profit:
                self.log(f'Sortie position courte - Prix: {current_price:.2f}')
                self.order = self.buy()

class ICTBacktester:
    """Classe principale pour le backtesting ICT"""
    
    def __init__(self, initial_capital: float = 10000.0):
        """
        Initialise le backtester
        
        Args:
            initial_capital: Capital initial pour le backtesting
        """
        self.initial_capital = initial_capital
        self.cerebro = None
        self.results = None
    
    def run_backtest(self, data: pd.DataFrame, strategy_params: Dict = None) -> Dict:
        """
        Lance le backtesting
        
        Args:
            data: DataFrame avec les données OHLCV
            strategy_params: Paramètres de la stratégie
        
        Returns:
            Résultats du backtesting
        """
        # Configuration de Backtrader
        self.cerebro = bt.Cerebro()
        
        # Ajout de la stratégie
        if strategy_params:
            self.cerebro.addstrategy(ICTStrategy, **strategy_params)
        else:
            self.cerebro.addstrategy(ICTStrategy)
        
        # Ajout des données
        data_feed = bt.feeds.PandasData(
            dataname=data,
            datetime='timestamp',
            open='open',
            high='high',
            low='low',
            close='close',
            volume='volume',
            openinterest=-1
        )
        self.cerebro.adddata(data_feed)
        
        # Configuration du broker
        self.cerebro.broker.setcash(self.initial_capital)
        self.cerebro.broker.setcommission(commission=0.001)  # 0.1% de commission
        
        # Ajout d'analyseurs
        self.cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        self.cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        self.cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        self.cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
        
        # Exécution du backtesting
        print("Démarrage du backtesting...")
        self.results = self.cerebro.run()
        
        # Extraction des résultats
        return self._extract_results()
    
    def _extract_results(self) -> Dict:
        """Extrait les résultats du backtesting"""
        if not self.results:
            return {}
        
        strategy = self.results[0]
        
        # Valeur finale du portefeuille
        final_value = self.cerebro.broker.getvalue()
        total_return = (final_value - self.initial_capital) / self.initial_capital * 100
        
        # Analyseurs
        sharpe = strategy.analyzers.sharpe.get_analysis()
        drawdown = strategy.analyzers.drawdown.get_analysis()
        returns = strategy.analyzers.returns.get_analysis()
        trades = strategy.analyzers.trades.get_analysis()
        
        # Statistiques de trading
        total_trades = trades.total.total if trades.total else 0
        won_trades = trades.won.total if trades.won else 0
        lost_trades = trades.lost.total if trades.lost else 0
        win_rate = (won_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return_pct': total_return,
            'sharpe_ratio': sharpe.get('sharperatio', 0),
            'max_drawdown_pct': drawdown.get('max', {}).get('drawdown', 0),
            'total_trades': total_trades,
            'won_trades': won_trades,
            'lost_trades': lost_trades,
            'win_rate_pct': win_rate,
            'avg_win': trades.won.pnl.average if trades.won else 0,
            'avg_loss': trades.lost.pnl.average if trades.lost else 0,
            'profit_factor': trades.won.pnl.total / abs(trades.lost.pnl.total) if trades.lost and trades.lost.pnl.total != 0 else 0
        }
    
    def plot_results(self, save_path: Optional[str] = None):
        """
        Affiche les résultats graphiques
        
        Args:
            save_path: Chemin pour sauvegarder le graphique
        """
        if not self.cerebro:
            print("Aucun backtesting exécuté")
            return
        
        # Configuration du graphique
        plt.style.use('seaborn-v0_8')
        fig, axes = plt.subplots(2, 1, figsize=(15, 10))
        
        # Graphique principal
        self.cerebro.plot(style='candlestick', volume=False, iplot=False)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def get_trade_log(self) -> List[Dict]:
        """Retourne le log des trades"""
        if not self.results:
            return []
        
        # Cette fonction nécessiterait une modification de la stratégie
        # pour enregistrer chaque trade dans un log
        return []

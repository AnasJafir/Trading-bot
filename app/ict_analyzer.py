"""
Analyseur ICT (Inner Circle Trader)
Détecte les Fair Value Gaps (FVG), Order Blocks et Liquidity Zones
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class FVG:
    """Fair Value Gap - Zone de prix non testée"""
    start_time: datetime
    end_time: datetime
    high: float
    low: float
    fvg_type: str  # 'bullish' ou 'bearish'
    strength: float  # Force du FVG (0-1)
    tested: bool = False

@dataclass
class OrderBlock:
    """Order Block - Zone d'accumulation/distribution institutionnelle"""
    start_time: datetime
    end_time: datetime
    high: float
    low: float
    ob_type: str  # 'bullish' ou 'bearish'
    strength: float
    tested: bool = False

@dataclass
class LiquidityZone:
    """Liquidity Zone - Zone de liquidité institutionnelle"""
    start_time: datetime
    end_time: datetime
    price: float
    zone_type: str  # 'equal_highs', 'equal_lows', 'liquidity_pool'
    strength: float
    tested: bool = False

class ICTAnalyzer:
    """Analyseur principal pour les concepts ICT"""
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialise l'analyseur avec les données OHLCV
        
        Args:
            data: DataFrame avec colonnes ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        """
        self.data = data.copy()
        self.data['timestamp'] = pd.to_datetime(self.data['timestamp'])
        self.data = self.data.sort_values('timestamp').reset_index(drop=True)
        
        # Calcul des indicateurs de base
        self._calculate_indicators()
        
        # Stockage des patterns détectés
        self.fvgs: List[FVG] = []
        self.order_blocks: List[OrderBlock] = []
        self.liquidity_zones: List[LiquidityZone] = []
    
    def _calculate_indicators(self):
        """Calcule les indicateurs techniques de base"""
        # Moving averages
        self.data['ema_20'] = self.data['close'].ewm(span=20).mean()
        self.data['ema_50'] = self.data['close'].ewm(span=50).mean()
        
        # ATR pour la volatilité
        high_low = self.data['high'] - self.data['low']
        high_close = np.abs(self.data['high'] - self.data['close'].shift())
        low_close = np.abs(self.data['low'] - self.data['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        self.data['atr'] = true_range.rolling(14).mean()
        
        # RSI
        delta = self.data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        self.data['rsi'] = 100 - (100 / (1 + rs))
    
    def detect_fvgs(self, min_gap_size: float = 0.0001) -> List[FVG]:
        """
        Détecte les Fair Value Gaps (FVG)
        
        Un FVG bullish se forme quand:
        - Le low de la bougie 3 est plus haut que le high de la bougie 1
        - Il y a une bougie 2 entre les deux
        
        Un FVG bearish se forme quand:
        - Le high de la bougie 3 est plus bas que le low de la bougie 1
        - Il y a une bougie 2 entre les deux
        """
        fvgs = []
        
        for i in range(2, len(self.data) - 1):
            # FVG Bullish
            if (self.data.iloc[i]['low'] > self.data.iloc[i-2]['high'] and
                self.data.iloc[i-1]['high'] < self.data.iloc[i-2]['high'] and
                self.data.iloc[i-1]['low'] > self.data.iloc[i]['low']):
                
                gap_size = self.data.iloc[i]['low'] - self.data.iloc[i-2]['high']
                if gap_size >= min_gap_size:
                    strength = min(gap_size / self.data.iloc[i]['atr'], 1.0)
                    
                    fvg = FVG(
                        start_time=self.data.iloc[i-2]['timestamp'],
                        end_time=self.data.iloc[i]['timestamp'],
                        high=self.data.iloc[i]['low'],
                        low=self.data.iloc[i-2]['high'],
                        fvg_type='bullish',
                        strength=strength
                    )
                    fvgs.append(fvg)
            
            # FVG Bearish
            elif (self.data.iloc[i]['high'] < self.data.iloc[i-2]['low'] and
                  self.data.iloc[i-1]['low'] > self.data.iloc[i-2]['low'] and
                  self.data.iloc[i-1]['high'] < self.data.iloc[i]['high']):
                
                gap_size = self.data.iloc[i-2]['low'] - self.data.iloc[i]['high']
                if gap_size >= min_gap_size:
                    strength = min(gap_size / self.data.iloc[i]['atr'], 1.0)
                    
                    fvg = FVG(
                        start_time=self.data.iloc[i-2]['timestamp'],
                        end_time=self.data.iloc[i]['timestamp'],
                        high=self.data.iloc[i-2]['low'],
                        low=self.data.iloc[i]['high'],
                        fvg_type='bearish',
                        strength=strength
                    )
                    fvgs.append(fvg)
        
        self.fvgs = fvgs
        return fvgs
    
    def detect_order_blocks(self, min_size: float = 0.0001) -> List[OrderBlock]:
        """
        Détecte les Order Blocks
        
        Un Order Block bullish se forme quand:
        - Une bougie forte (body > 70% de la range) est suivie d'une correction
        - La correction ne dépasse pas 50% du body de la bougie forte
        
        Un Order Block bearish se forme quand:
        - Une bougie forte baissière est suivie d'une correction
        - La correction ne dépasse pas 50% du body de la bougie forte
        """
        order_blocks = []
        
        for i in range(1, len(self.data) - 5):
            current = self.data.iloc[i]
            prev = self.data.iloc[i-1]
            
            # Calcul du body et de la range
            body_size = abs(current['close'] - current['open'])
            total_range = current['high'] - current['low']
            
            if total_range == 0:
                continue
                
            body_ratio = body_size / total_range
            
            # Bougie forte (body > 70% de la range)
            if body_ratio > 0.7:
                # Order Block Bullish
                if current['close'] > current['open']:  # Bougie haussière
                    # Vérifier si la correction ne dépasse pas 50% du body
                    correction_start = i + 1
                    for j in range(correction_start, min(correction_start + 5, len(self.data))):
                        if self.data.iloc[j]['low'] <= current['open'] + (body_size * 0.5):
                            # Order Block confirmé
                            strength = min(body_ratio, 1.0)
                            
                            ob = OrderBlock(
                                start_time=current['timestamp'],
                                end_time=self.data.iloc[j]['timestamp'],
                                high=current['high'],
                                low=current['open'] + (body_size * 0.5),
                                ob_type='bullish',
                                strength=strength
                            )
                            order_blocks.append(ob)
                            break
                
                # Order Block Bearish
                elif current['close'] < current['open']:  # Bougie baissière
                    # Vérifier si la correction ne dépasse pas 50% du body
                    correction_start = i + 1
                    for j in range(correction_start, min(correction_start + 5, len(self.data))):
                        if self.data.iloc[j]['high'] >= current['open'] - (body_size * 0.5):
                            # Order Block confirmé
                            strength = min(body_ratio, 1.0)
                            
                            ob = OrderBlock(
                                start_time=current['timestamp'],
                                end_time=self.data.iloc[j]['timestamp'],
                                high=current['open'] - (body_size * 0.5),
                                low=current['low'],
                                ob_type='bearish',
                                strength=strength
                            )
                            order_blocks.append(ob)
                            break
        
        self.order_blocks = order_blocks
        return order_blocks
    
    def detect_liquidity_zones(self, tolerance: float = 0.0001) -> List[LiquidityZone]:
        """
        Détecte les Liquidity Zones
        
        - Equal Highs: Plusieurs sommets à un niveau similaire
        - Equal Lows: Plusieurs creux à un niveau similaire
        - Liquidity Pools: Zones de forte activité de trading
        """
        liquidity_zones = []
        
        # Détection des Equal Highs
        for i in range(20, len(self.data) - 20):
            current_high = self.data.iloc[i]['high']
            
            # Chercher des highs similaires dans une fenêtre de 40 bougies
            similar_highs = []
            for j in range(max(0, i-20), min(len(self.data), i+20)):
                if j != i and abs(self.data.iloc[j]['high'] - current_high) <= tolerance:
                    similar_highs.append(j)
            
            if len(similar_highs) >= 2:  # Au moins 2 highs similaires
                strength = len(similar_highs) / 10.0  # Normalisé
                
                zone = LiquidityZone(
                    start_time=self.data.iloc[i-20]['timestamp'],
                    end_time=self.data.iloc[i+20]['timestamp'],
                    price=current_high,
                    zone_type='equal_highs',
                    strength=min(strength, 1.0)
                )
                liquidity_zones.append(zone)
        
        # Détection des Equal Lows
        for i in range(20, len(self.data) - 20):
            current_low = self.data.iloc[i]['low']
            
            # Chercher des lows similaires dans une fenêtre de 40 bougies
            similar_lows = []
            for j in range(max(0, i-20), min(len(self.data), i+20)):
                if j != i and abs(self.data.iloc[j]['low'] - current_low) <= tolerance:
                    similar_lows.append(j)
            
            if len(similar_lows) >= 2:  # Au moins 2 lows similaires
                strength = len(similar_lows) / 10.0  # Normalisé
                
                zone = LiquidityZone(
                    start_time=self.data.iloc[i-20]['timestamp'],
                    end_time=self.data.iloc[i+20]['timestamp'],
                    price=current_low,
                    zone_type='equal_lows',
                    strength=min(strength, 1.0)
                )
                liquidity_zones.append(zone)
        
        self.liquidity_zones = liquidity_zones
        return liquidity_zones
    
    def analyze_all(self) -> Dict:
        """
        Effectue une analyse complète et retourne tous les patterns détectés
        
        Returns:
            Dict contenant tous les patterns détectés
        """
        # Détection de tous les patterns
        fvgs = self.detect_fvgs()
        order_blocks = self.detect_order_blocks()
        liquidity_zones = self.detect_liquidity_zones()
        
        return {
            'fvgs': [self._fvg_to_dict(fvg) for fvg in fvgs],
            'order_blocks': [self._ob_to_dict(ob) for ob in order_blocks],
            'liquidity_zones': [self._lz_to_dict(lz) for lz in liquidity_zones],
            'summary': {
                'total_fvgs': len(fvgs),
                'total_order_blocks': len(order_blocks),
                'total_liquidity_zones': len(liquidity_zones),
                'analysis_timestamp': datetime.now().isoformat()
            }
        }
    
    def _fvg_to_dict(self, fvg: FVG) -> Dict:
        """Convertit un FVG en dictionnaire pour la sérialisation JSON"""
        return {
            'start_time': fvg.start_time.isoformat(),
            'end_time': fvg.end_time.isoformat(),
            'high': fvg.high,
            'low': fvg.low,
            'type': fvg.fvg_type,
            'strength': fvg.strength,
            'tested': fvg.tested
        }
    
    def _ob_to_dict(self, ob: OrderBlock) -> Dict:
        """Convertit un Order Block en dictionnaire pour la sérialisation JSON"""
        return {
            'start_time': ob.start_time.isoformat(),
            'end_time': ob.end_time.isoformat(),
            'high': ob.high,
            'low': ob.low,
            'type': ob.ob_type,
            'strength': ob.strength,
            'tested': ob.tested
        }
    
    def _lz_to_dict(self, lz: LiquidityZone) -> Dict:
        """Convertit une Liquidity Zone en dictionnaire pour la sérialisation JSON"""
        return {
            'start_time': lz.start_time.isoformat(),
            'end_time': lz.end_time.isoformat(),
            'price': lz.price,
            'type': lz.zone_type,
            'strength': lz.strength,
            'tested': lz.tested
        }

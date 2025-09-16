# Bot de Trading ICT (Inner Circle Trader)

Un bot de trading automatisé basé sur les concepts de l'Inner Circle Trader (ICT) pour l'analyse des marchés financiers et la génération de signaux de trading.

## 🎯 Fonctionnalités

### Analyse ICT
- **Fair Value Gaps (FVG)** : Détection automatique des zones de prix non testées
- **Order Blocks** : Identification des zones d'accumulation/distribution institutionnelle
- **Liquidity Zones** : Détection des equal highs/lows et pools de liquidité
- **Analyse de structure** : Évaluation de la structure du marché

### Backtesting
- Test des stratégies sur données historiques
- Métriques de performance détaillées (Sharpe Ratio, Drawdown, etc.)
- Graphiques interactifs d'évolution du capital
- Configuration flexible des paramètres

### Trading Automatique
- Exécution automatique des trades basés sur les signaux ICT
- Gestion du risque intégrée (position sizing, stop loss, take profit)
- Support multi-brokers (Binance, Bybit, Yahoo Finance)
- Interface web intuitive

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de packages Python)

### Installation des dépendances

```bash
# Cloner le projet
git clone <repository-url>
cd trading-bot

# Installer les dépendances
pip install -r requirements.txt
```

### Configuration

1. **Configuration du broker** (optionnel) :
   - Éditez le fichier `config.yaml`
   - Configurez vos clés API pour Binance/Bybit si nécessaire
   - Yahoo Finance fonctionne sans configuration

2. **Lancement de l'application** :
   ```bash
   python run.py
   ```

3. **Accès à l'interface web** :
   - Ouvrez votre navigateur sur `http://127.0.0.1:5000`

## 📊 Utilisation

### 1. Configuration
- Accédez à l'onglet "Configuration" pour paramétrer votre broker
- Définissez le symbole et timeframe par défaut
- Configurez le risque par trade

### 2. Analyse en temps réel
- Utilisez le Dashboard pour analyser les marchés
- Sélectionnez un symbole et timeframe
- Visualisez les patterns ICT détectés
- Consultez les signaux de trading générés

### 3. Backtesting
- Accédez à l'onglet "Backtesting"
- Configurez la période et les paramètres de stratégie
- Lancez le backtest et analysez les résultats
- Exportez les résultats pour analyse approfondie

## 🔧 Configuration

### Fichier config.yaml

```yaml
# Configuration du broker
broker:
  type: yahoo  # yahoo, binance, bybit
  api_key: ""  # Votre clé API
  secret: ""   # Votre secret API
  sandbox: true  # Mode sandbox

# Configuration du trading
trading:
  default_symbol: "BTC-USD"
  default_timeframe: "1h"
  risk_per_trade: 0.02  # 2% du capital

# Configuration du backtesting
backtesting:
  initial_capital: 10000
  commission: 0.001  # 0.1% de commission
```

### Brokers supportés

| Broker | Type | Configuration requise | Trading |
|--------|------|---------------------|---------|
| Yahoo Finance | Gratuit | Aucune | ❌ Données uniquement |
| Binance | Crypto | API Key + Secret | ✅ |
| Bybit | Crypto | API Key + Secret | ✅ |
| MetaTrader5 | Forex/CFD | Bientôt | 🔄 En développement |

## 📈 Concepts ICT Implémentés

### Fair Value Gaps (FVG)
- Détection des gaps de prix non testés
- Classification bullish/bearish
- Calcul de la force du signal
- Suivi des tests de zone

### Order Blocks
- Identification des zones d'accumulation/distribution
- Validation par correction de 50% maximum
- Classification institutionnelle
- Gestion des tests de zone

### Liquidity Zones
- Détection des equal highs/lows
- Identification des pools de liquidité
- Calcul de la force de la zone
- Suivi des tests de liquidité

## 🛡️ Gestion du Risque

### Position Sizing
- Calcul basé sur l'ATR (Average True Range)
- Risque par trade configurable
- Limitation de la taille de position
- Gestion du capital disponible

### Stop Loss & Take Profit
- Stop Loss basé sur l'ATR (multiplicateur configurable)
- Take Profit basé sur l'ATR (ratio configurable)
- Gestion automatique des sorties
- Protection du capital

## 📊 Métriques de Performance

### Backtesting
- **Rendement total** : Gain/Perte en pourcentage
- **Sharpe Ratio** : Ratio risque/rendement
- **Drawdown maximum** : Perte maximale
- **Taux de réussite** : Pourcentage de trades gagnants
- **Profit Factor** : Ratio gains/pertes

### Trading en Temps Réel
- Suivi des positions ouvertes
- Calcul du P&L en temps réel
- Monitoring des signaux
- Alertes de trading

## 🔍 API REST

### Endpoints disponibles

```bash
# Analyse ICT
GET /api/analyze/{symbol}?timeframe=1h&limit=1000

# Signaux de trading
GET /api/signals/{symbol}?timeframe=1h

# Backtesting
POST /api/backtest
{
  "symbol": "BTC-USD",
  "timeframe": "1h",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31"
}

# Configuration
GET /api/config
POST /api/config

# Données de marché
GET /api/data/{symbol}?timeframe=1h&limit=1000
```

## 🚨 Avertissements

### Trading à Risque
- Le trading comporte des risques de perte
- Testez toujours vos stratégies en backtesting
- Utilisez le mode sandbox pour les tests
- Ne tradez jamais plus que vous ne pouvez perdre

### Responsabilité
- Ce logiciel est fourni à des fins éducatives
- L'utilisateur est responsable de ses décisions de trading
- Aucune garantie de profit n'est donnée
- Utilisez à vos propres risques

## 🤝 Contribution

### Développement
1. Fork du projet
2. Création d'une branche feature
3. Commit des modifications
4. Push vers la branche
5. Création d'une Pull Request

### Améliorations possibles
- Support de MetaTrader5
- Intégration TradingView
- Extension navigateur
- Mobile app
- Machine Learning

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

### Documentation
- Consultez les commentaires dans le code
- Lisez la documentation des APIs
- Explorez les exemples d'utilisation

### Problèmes
- Créez une issue sur GitHub
- Décrivez le problème en détail
- Incluez les logs d'erreur
- Spécifiez votre configuration

## 🎓 Apprentissage ICT

### Ressources recommandées
- [Inner Circle Trader YouTube](https://youtube.com/@innercircletrader)
- [ICT Concepts Documentation](https://ictconcepts.com)
- [Trading Community Forums](https://tradingview.com)

### Concepts clés
- Market Structure
- Liquidity Concepts
- Order Flow Analysis
- Institutional Trading

---

**Développé avec ❤️ pour la communauté de trading ICT**

*Version 1.0.0 - Décembre 2024*

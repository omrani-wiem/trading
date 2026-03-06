# APIs Gratuites pour Simulation de Trading - Marché Tunisien

## 📊 Contexte du Marché Tunisien

La **Bourse des Valeurs Mobilières de Tunis (BVMT)** n'offre pas d'API publique gratuite et bien documentée. Pour créer une plateforme de simulation de trading (paper trading) avec des données réelles, nous utilisons plusieurs APIs gratuites internationales.

## 🎯 APIs Intégrées dans ce Projet

### 1. **Alpha Vantage** ⭐ RECOMMANDÉE
- **Site**: https://www.alphavantage.co/
- **Clé API**: Gratuite (https://www.alphavantage.co/support/#api-key)
- **Limites**: 500 requêtes/jour (tier gratuit)
- **Données disponibles**:
  - Actions internationales (incluant certaines actions tunisiennes via symboles globaux)
  - Forex (TND/USD, EUR/TND, etc.)
  - Cryptomonnaies
  - Données historiques complètes
  - Indicateurs techniques (RSI, MACD, SMA, EMA, etc.)
  - Sentiment de marché et actualités

**Avantages pour la Tunisie**:
- Support du Dinar Tunisien (TND) en Forex
- Données macro-économiques
- Excellente pour simulation réaliste

### 2. **Finnhub** 
- **Site**: https://finnhub.io/
- **Clé API**: Gratuite (https://finnhub.io/register)
- **Limites**: 60 requêtes/minute (tier gratuit)
- **Données disponibles**:
  - Prix en temps réel (avec délai de 15 min sur tier gratuit)
  - Actualités financières
  - Sentiment de marché
  - Calendrier économique
  - Données fondamentales des entreprises

**Avantages**:
- WebSocket pour données en temps réel
- Actualités financières mondiales
- Calendrier économique

### 3. **Twelve Data**
- **Site**: https://twelvedata.com/
- **Clé API**: Gratuite (https://twelvedata.com/pricing)
- **Limites**: 800 requêtes/jour (tier gratuit)
- **Données disponibles**:
  - Actions, Forex, Crypto, ETFs
  - Indices mondiaux
  - Données historiques
  - Indicateurs techniques

**Avantages pour marchés émergents**:
- Bonne couverture des marchés MENA
- Support de nombreux pairs de devises incluant TND
- API simple et bien documentée

### 4. **Yahoo Finance (yfinance)** ✅ DÉJÀ INTÉGRÉE
- **Package**: yfinance (Python)
- **Limites**: Aucune limite stricte, mais rate limiting informel
- **Données disponibles**:
  - Actions internationales
  - Indices
  - Forex
  - Commodités
  - Cryptos

**Utilisation actuelle**: Base du système de données de marché

## 🇹🇳 Solutions Spécifiques au Marché Tunisien

### Actions Tunisiennes sur la BVMT
Pour intégrer les actions tunisiennes directement:

#### Option 1: Scraping Web (Non recommandé en production)
```python
# Scraper les données depuis le site de la BVMT
# URL: https://www.bvmt.com.tn/
# ATTENTION: Vérifier les conditions d'utilisation
```

#### Option 2: Symboles Globaux via APIs
Certaines grandes entreprises tunisiennes sont listées sur d'autres bourses:
- Utiliser les symboles internationaux via Alpha Vantage/Yahoo Finance
- Exemples de sociétés tunisiennes:
  - Banques: STB, BNA, BIAT, ATB
  - Télécoms: Tunisie Télécom, Orange Tunisie
  - Industrie: Poulina Group Holding, SIPHAT

#### Option 3: Simulation avec Données Synthétiques Réalistes
Pour les actions purement tunisiennes non disponibles via API:
```python
# Générer des données basées sur:
# - Patterns historiques de la BVMT
# - Volatilité typique du marché tunisien
# - Événements économiques locaux
```

### Forex - Dinar Tunisien (TND)
✅ **Alpha Vantage** supporte les paires avec TND:
- TND/USD
- EUR/TND
- TND/EUR
- Et autres paires majeures

## 📈 Architecture de Simulation (Paper Trading)

### Fonctionnalités Implémentées
1. **Portefeuille Virtuel**: 
   - Capital initial configurable (ex: 10,000 TND)
   - Historique complet des transactions
   
2. **Ordres de Trading**:
   - Market Orders (exécution immédiate)
   - Limit Orders (prix limite)
   - Stop Loss / Take Profit
   
3. **Données en Temps Réel**:
   - Prix actualisés via APIs
   - Calcul automatique P&L (Profit & Loss)
   - Graphiques et statistiques

4. **Commission & Frais**:
   - Commission par transaction (0.1% par défaut)
   - Spread réaliste

## 🔧 Configuration

### Obtenir les Clés API Gratuites

1. **Alpha Vantage**:
   ```
   1. Visitez: https://www.alphavantage.co/support/#api-key
   2. Remplissez le formulaire (email requis)
   3. Clé API envoyée instantanément
   ```

2. **Finnhub**:
   ```
   1. Visitez: https://finnhub.io/register
   2. Créez un compte gratuit
   3. Clé API disponible dans le dashboard
   ```

3. **Twelve Data**:
   ```
   1. Visitez: https://twelvedata.com/pricing
   2. Choisissez le plan Basic (gratuit)
   3. Clé API dans votre profil
   ```

### Fichier .env
```env
# APIs de Marché
ALPHA_VANTAGE_API_KEY=votre_clé_alpha_vantage
FINNHUB_API_KEY=votre_clé_finnhub
TWELVE_DATA_API_KEY=votre_clé_twelve_data

# Configuration de Simulation
INITIAL_BALANCE=10000.00
DEFAULT_CURRENCY=TND
COMMISSION_RATE=0.001
```

## 📊 Exemples d'Utilisation

### Récupérer le Prix d'une Action
```python
# Via Alpha Vantage
quote = await market_service.get_quote_alpha_vantage("AAPL")

# Via Finnhub
quote = await market_service.get_quote_finnhub("AAPL")

# Via Yahoo Finance (actuel)
quote = await market_service.get_quote("AAPL")
```

### Forex TND/USD
```python
# Taux de change en temps réel
exchange_rate = await market_service.get_forex_rate("TND", "USD")
```

### Passer un Ordre (Simulation)
```python
order = await trading_service.create_order(
    user_id=1,
    symbol="AAPL",
    side="BUY",
    quantity=10,
    order_type="MARKET"
)
# Ordre exécuté instantanément en simulation
# Capital virtuel débité automatiquement
```

## 🎯 Recommandations pour Production

1. **API Principale**: Alpha Vantage
   - Plus complète pour forex (TND)
   - Données macro-économiques
   
2. **API Secondaire**: Finnhub
   - Actualités et sentiment
   - Calendrier économique
   
3. **Backup**: Yahoo Finance via yfinance
   - Déjà intégré
   - Fiable et rapide

4. **Données BVMT**: 
   - Intégrer un scraper respectueux (avec rate limiting)
   - Ou saisir manuellement les principales actions tunisiennes
   - Ou utiliser des données simulées basées sur patterns réels

## 🔒 Conformité et Légalité

⚠️ **Important**: 
- Ce système est une **SIMULATION** (paper trading)
- Aucune transaction réelle n'est effectuée
- Aucune connexion à un broker réel
- Données fournies à titre éducatif uniquement
- Toujours mentionner clairement aux utilisateurs qu'il s'agit d'une simulation

## 📚 Ressources Supplémentaires

- Documentation BVMT: https://www.bvmt.com.tn/
- Banque Centrale de Tunisie (BCT): http://www.bct.gov.tn/
- Alpha Vantage Docs: https://www.alphavantage.co/documentation/
- Finnhub Docs: https://finnhub.io/docs/api
- Twelve Data Docs: https://twelvedata.com/docs

## 🚀 Prochaines Étapes

1. ✅ Obtenir les clés API gratuites
2. ✅ Configurer le fichier .env
3. ✅ Tester les intégrations
4. 📊 Ajouter des actions tunisiennes populaires
5. 📱 Interface utilisateur pour le trading simulé
6. 📈 Dashboard avec statistiques et performance

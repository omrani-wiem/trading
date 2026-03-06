# 🇹🇳 Plateforme de Simulation Trading - Marché Tunisien

## 🎯 Qu'est-ce que c'est ?

Une plateforme complète de **simulation de trading** (paper trading) qui permet de :
- 📊 Suivre le marché tunisien (BVMT - Bourse de Tunis)
- 💱 Trader des actions tunisiennes en simulation
- 📈 Accéder aux taux de change du Dinar Tunisien (TND)
- 🌍 Trader des actions internationales
- 📰 Suivre les actualités financières
- 📅 Consulter le calendrier économique
- 💼 Gérer un portefeuille virtuel

**⚠️ IMPORTANT** : Aucune transaction réelle n'est effectuée. Tout est simulé avec des données de marché en temps réel.

---

## ✨ Nouvelles Fonctionnalités Intégrées

### 🇹🇳 Marché Tunisien (BVMT)

1. **12 actions tunisiennes** disponibles :
   - 🏦 **Banques** : BIAT, STB, BNA, ATB, Attijari Bank
   - 📱 **Télécoms** : Tunisie Télécom, Orange Tunisie
   - 🏭 **Industrie** : Poulina, SIPHAT, SFBT
   - ✈️ **Services** : Tunisair, STEQ

2. **Indice TUNINDEX** de la BVMT avec :
   - Valeur en temps réel simulée
   - Capitalisation boursière
   - Volume de transactions

3. **Taux de change TND** (Dinar Tunisien) :
   - TND/USD, TND/EUR, TND/GBP, TND/CHF
   - Prix bid/ask pour simulation réaliste
   - Via Alpha Vantage API

### 🌐 APIs Gratuites Intégrées

#### ⭐ Alpha Vantage (RECOMMANDÉE)
- Support du **Dinar Tunisien** (TND) en forex
- Actions internationales
- Données historiques complètes
- Indicateurs techniques
- **500 requêtes/jour gratuit**

#### 📰 Finnhub
- Actualités financières en temps réel
- Sentiment de marché (bullish/bearish)
- Calendrier économique mondial
- **60 requêtes/minute gratuit**

#### 📊 Twelve Data
- Excellente couverture des marchés émergents
- Support des marchés MENA
- **800 requêtes/jour gratuit**

#### 📈 Yahoo Finance (yfinance)
- API de secours (fallback automatique)
- Actions, indices, forex, crypto
- Déjà intégrée

### 🔄 Fallback Multi-API

Le système essaie automatiquement plusieurs APIs si l'une échoue :
```
Alpha Vantage → Yahoo Finance → Finnhub → Twelve Data
```

Vous ne perdez jamais l'accès aux données !

---

## 📁 Structure du Projet

```
Ai_agent/
├── API_TRADING_TUNISIE.md      # Documentation technique des APIs
├── GUIDE_API.md                 # Guide d'utilisation complet (FRANÇAIS)
├── README_TUNISIE.md            # Ce fichier
│
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   └── market_service.py    # ✨ Service amélioré avec:
│   │   │                            #    - Alpha Vantage
│   │   │                            #    - Finnhub
│   │   │                            #    - Twelve Data
│   │   │                            #    - TunisianMarketService (BVMT)
│   │   │                            #    - Forex TND
│   │   │                            #    - Actualités
│   │   │                            #    - Sentiment de marché
│   │   │
│   │   ├── api/
│   │   │   └── market.py             # ✨ Nouveaux endpoints:
│   │   │                            #    - /tunisian/stocks
│   │   │                            #    - /tunisian/quote/{symbol}
│   │   │                            #    - /tunisian/index
│   │   │                            #    - /forex/tnd
│   │   │                            #    - /forex/{from}/{to}
│   │   │                            #    - /sentiment/{symbol}
│   │   │
│   │   └── config/
│   │       └── settings.py           # ✨ Nouvelles configurations
│   │
│   ├── .env.example                  # ✨ Template avec clés API
│   ├── .env                          # À configurer avec vos clés
│   └── test_tunisian_api.py          # ✨ Script de test
│
└── frontend/                         # Interface React (à personnaliser)
```

---

## 🚀 Installation Rapide

### Étape 1 : Obtenir les Clés API Gratuites

#### 1. Alpha Vantage (ESSENTIEL pour TND)
```
🔗 https://www.alphavantage.co/support/#api-key
📝 Remplissez le formulaire → Clé instantanée
⏱️ 2 minutes
```

#### 2. Finnhub (Pour actualités)
```
🔗 https://finnhub.io/register
📝 Créez un compte → Dashboard → API Key
⏱️ 3 minutes
```

#### 3. Twelve Data (OPTIONNEL)
```
🔗 https://twelvedata.com/pricing
📝 Plan Basic (gratuit) → Votre profil → API Key
⏱️ 3 minutes
```

**⏱️ Total : ~10 minutes pour tout configurer !**

### Étape 2 : Configurer le Projet

```powershell
# 1. Naviguer vers le dossier backend
cd c:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\backend

# 2. Copier le template de configuration
Copy-Item .env.example .env

# 3. Éditer .env avec vos clés API
# Ouvrir avec VS Code ou Notepad
code .env
```

Dans `.env`, remplacez :
```env
ALPHA_VANTAGE_API_KEY=VOTRE_VRAIE_CLÉ_ICI
FINNHUB_API_KEY=VOTRE_VRAIE_CLÉ_ICI
TWELVE_DATA_API_KEY=VOTRE_VRAIE_CLÉ_ICI

INITIAL_BALANCE=10000.00
DEFAULT_CURRENCY=TND
```

### Étape 3 : Démarrer le Serveur

```powershell
# Activer l'environnement virtuel
& c:\Users\omran\OneDrive\Desktop\IHEC\.venv\Scripts\Activate.ps1

# Installer les dépendances (si nécessaire)
pip install -r backend/requirements.txt

# Démarrer le serveur
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**✅ Le serveur démarre sur : http://localhost:8000**

**📚 Documentation interactive : http://localhost:8000/docs**

---

## 📊 Exemples d'Utilisation

### 1. Afficher les Actions Tunisiennes

```bash
GET http://localhost:8000/api/market/tunisian/stocks
```

**Réponse :**
```json
{
  "stocks": [
    {"symbol": "BIAT.TN", "name": "BIAT", "sector": "Banking"},
    {"symbol": "STB.TN", "name": "STB", "sector": "Banking"},
    {"symbol": "TT.TN", "name": "Tunisie Télécom", "sector": "Telecom"}
  ],
  "count": 12
}
```

### 2. Prix d'une Action Tunisienne

```bash
GET http://localhost:8000/api/market/tunisian/quote/BIAT.TN
```

**Réponse :**
```json
{
  "symbol": "BIAT.TN",
  "price": 96.240,
  "change": 0.740,
  "change_percent": 0.78,
  "volume": 125430
}
```

### 3. Indice TUNINDEX

```bash
GET http://localhost:8000/api/market/tunisian/index
```

**Réponse :**
```json
{
  "name": "TUNINDEX",
  "value": 8267.45,
  "change": 17.45,
  "change_percent": 0.21,
  "market_cap": "18.5B TND"
}
```

### 4. Taux de Change TND

```bash
GET http://localhost:8000/api/market/forex/tnd
```

**Réponse :**
```json
{
  "base_currency": "TND",
  "rates": {
    "TND/USD": 0.3215,
    "TND/EUR": 0.2985,
    "TND/GBP": 0.2598
  }
}
```

### 5. Passer un Ordre (Simulation)

```bash
POST http://localhost:8000/api/trading/orders
Content-Type: application/json

{
  "symbol": "BIAT.TN",
  "side": "BUY",
  "order_type": "MARKET",
  "quantity": 10
}
```

**Réponse :**
```json
{
  "id": 123,
  "symbol": "BIAT.TN",
  "status": "FILLED",
  "quantity": 10,
  "price": 96.240,
  "total_cost": 971.62,
  "commission": 9.62
}
```

**💰 Votre capital virtuel est automatiquement débité !**

---

## 🧪 Tester les APIs

Utilisez le script de test fourni :

```powershell
cd backend
python test_tunisian_api.py
```

**Ce que le script teste :**
- ✅ Liste des actions tunisiennes
- ✅ Cours BIAT
- ✅ Indice TUNINDEX
- ✅ Taux de change TND
- ✅ Cours actions US
- ✅ Actualités financières
- ✅ Calendrier économique
- ✅ Sentiment de marché

---

## 📚 Documentation Complète

### Pour les Développeurs
👉 **[API_TRADING_TUNISIE.md](API_TRADING_TUNISIE.md)**
- Architecture technique
- Détails des APIs
- Patterns de code

### Pour les Utilisateurs
👉 **[GUIDE_API.md](GUIDE_API.md)**
- Configuration étape par étape
- Exemples de requêtes
- Résolution de problèmes

---

## 🎯 Cas d'Usage

### Étudiant en Finance
```
✅ Apprendre le trading sans risque
✅ Comprendre les mécanismes de marché
✅ Tester des stratégies
✅ Suivre le marché tunisien
```

### Développeur
```
✅ Intégrer des données de marché dans une app
✅ Créer un portfolio tracker
✅ Développer un bot de trading simulé
✅ Analyser le sentiment de marché
```

### Trader Débutant
```
✅ S'entraîner avant de trader en réel
✅ Tester différentes stratégies
✅ Comprendre l'impact des actualités
✅ Gérer émotions et discipline
```

---

## 🔒 Conformité & Sécurité

### Ce qui EST inclus ✅
- Simulation complète de trading (paper trading)
- Données de marché en temps réel
- Gestion de portefeuille virtuel
- Historique des transactions simulées
- Calcul P&L (Profit & Loss)

### Ce qui N'EST PAS inclus ❌
- ❌ Aucune connexion à un broker réel
- ❌ Aucune transaction d'argent réel
- ❌ Aucune information bancaire stockée
- ❌ Aucun conseil en investissement

**⚠️ Cette plateforme est UNIQUEMENT éducative et de simulation.**

---

## 🆘 Support & Dépannage

### Problème : "API key not configured"
**Solution :**
1. Vérifiez votre fichier `.env`
2. Redémarrez le serveur
3. Vérifiez la validité de la clé sur le site de l'API

### Problème : "Rate limit exceeded"
**Solution :**
- Attendez quelques minutes
- Le système bascule automatiquement sur une autre API
- Envisagez un plan payant si besoin

### Problème : "No data for symbol"
**Solution :**
- Vérifiez le symbole (ex: `BIAT.TN` pour BIAT)
- Utilisez `/tunisian/quote/` pour actions tunisiennes
- Essayez une autre API via `/quote/{symbol}/multi-api`

---

## 🚀 Prochaines Améliorations

- [ ] Scraper réel de la BVMT (avec respect rate limiting)
- [ ] Indicateurs techniques pour actions tunisiennes
- [ ] Backtesting avec données historiques
- [ ] Alertes de prix en temps réel
- [ ] Analyse technique automatisée
- [ ] Intégration de l'IA pour suggestions de trading
- [ ] Application mobile (React Native)

---

## 📞 Contact & Contribution

Ce projet est open-source et accueille les contributions !

### Contribuer
1. Fork le projet
2. Créez une branche (`git checkout -b feature/NouvelleFonctionnalite`)
3. Committez vos changements
4. Push vers la branche
5. Ouvrez une Pull Request

---

## 📄 Licence

Ce projet est à usage éducatif. Consultez toujours un conseiller financier professionnel avant de prendre des décisions d'investissement.

---

## 🙏 Remerciements

- **Alpha Vantage** pour les données forex TND
- **Finnhub** pour les actualités et sentiment
- **Twelve Data** pour la couverture des marchés émergents
- **BVMT** (Bourse de Tunis) pour l'inspiration

---

**🇹🇳 Fait avec ❤️ pour la communauté tunisienne du trading**

**📈 Bon Trading (Simulé) ! 🚀**

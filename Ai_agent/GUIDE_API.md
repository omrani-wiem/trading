# 🚀 Guide de Configuration des APIs - Trading Tunisie

## 📋 Table des Matières
1. [Introduction](#introduction)
2. [Obtenir les Clés API Gratuites](#obtenir-les-clés-api)
3. [Configuration du Projet](#configuration-du-projet)
4. [Utilisation des APIs](#utilisation-des-apis)
5. [Exemples de Requêtes](#exemples-de-requêtes)
6. [Dépannage](#dépannage)

---

## 🎯 Introduction

Ce projet vous permet de créer une plateforme de **simulation de trading** (paper trading) pour le marché tunisien et international. Aucune transaction réelle n'est effectuée - tout est simulé avec des données de marché en temps réel.

### Pourquoi plusieurs APIs ?
- **Alpha Vantage** : Support du Dinar Tunisien (TND), données forex et macro-économiques
- **Finnhub** : Actualités financières, sentiment de marché, calendrier économique
- **Twelve Data** : Bonne couverture des marchés émergents
- **Yahoo Finance** : API de secours (déjà intégrée)

---

## 🔑 Obtenir les Clés API Gratuites

### 1. Alpha Vantage (RECOMMANDÉ ⭐)

**Pourquoi ?** Support du TND (Dinar Tunisien) pour le forex, essentielpour le marché tunisien.

**Étapes :**

1. Visitez : https://www.alphavantage.co/support/#api-key
2. Remplissez le formulaire simple :
   - Prénom et nom
   - Email
   - Organisation (vous pouvez mettre "Personnel" ou "Étudiant")
3. Cliquez sur **"GET FREE API KEY"**
4. Votre clé API est affichée immédiatement et envoyée par email

**Limites Gratuites :**
- 500 requêtes par jour
- 5 requêtes par minute
- Largement suffisant pour une simulation

**Exemple de clé :** `ABC123XYZ456` (20 caractères alphanumériques)

---

### 2. Finnhub

**Pourquoi ?** Actualités financières en temps réel, sentiment de marché, calendrier économique.

**Étapes :**

1. Visitez : https://finnhub.io/register
2. Créez un compte gratuit :
   - Email
   - Mot de passe
   - Nom
3. Confirmez votre email
4. Connectez-vous au dashboard : https://finnhub.io/dashboard
5. Votre clé API est visible immédiatement dans le dashboard

**Limites Gratuites :**
- 60 requêtes par minute
- Actualités avec délai de 15 minutes (suffisant pour simulation)
- Accès au calendrier économique

**Exemple de clé :** `c123abc456def789` (16 caractères alphanumériques)

---

### 3. Twelve Data (OPTIONNEL)

**Pourquoi ?** Excellente couverture des marchés MENA et émergents.

**Étapes :**

1. Visitez : https://twelvedata.com/pricing
2. Cliquez sur **"Start Free"** sous le plan Basic
3. Créez un compte :
   - Email
   - Mot de passe
4. Confirmez votre email
5. Connectez-vous et allez dans **API** → **API Key**
6. Votre clé est visible dans votre profil

**Limites Gratuites :**
- 800 requêtes par jour
- 8 requêtes par minute
- Accès à 200+ bourses mondiales

**Exemple de clé :** `a1b2c3d4e5f6g7h8i9j0k1l2` (24 caractères)

---

## ⚙️ Configuration du Projet

### Étape 1 : Copier le fichier de configuration

```powershell
# Dans le dossier backend
cd c:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\backend
Copy-Item .env.example .env
```

### Étape 2 : Éditer le fichier .env

Ouvrez le fichier `.env` avec un éditeur de texte (VS Code, Notepad++, etc.) et remplacez les valeurs :

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/trading_platform

# Security
SECRET_KEY=votre-secret-key-aleatoire-tres-longue-et-securisee-123456789
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379

# === API Keys (IMPORTANT) ===
# Collez vos vraies clés API ici :
ALPHA_VANTAGE_API_KEY=ABC123XYZ456
FINNHUB_API_KEY=c123abc456def789
TWELVE_DATA_API_KEY=a1b2c3d4e5f6g7h8i9j0k1l2

# === Trading Simulation ===
INITIAL_BALANCE=10000.00
DEFAULT_CURRENCY=TND
COMMISSION_RATE=0.001

# Compliance
REGULATED_BY=AMF,FCA
REGULATION_ENABLED=true
```

**⚠️ IMPORTANT :**
- Remplacez `ABC123XYZ456` par votre vraie clé Alpha Vantage
- Remplacez `c123abc456def789` par votre vraie clé Finnhub
- Remplacez `a1b2c3d4e5f6g7h8i9j0k1l2` par votre vraie clé Twelve Data
- Si vous n'avez pas Twelve Data, laissez vide : `TWELVE_DATA_API_KEY=`

### Étape 3 : Vérifier les dépendances Python

Le fichier `requirements.txt` inclut déjà toutes les bibliothèques nécessaires. Réinstallez-les :

```powershell
# Activer l'environnement virtuel
& c:\Users\omran\OneDrive\Desktop\IHEC\.venv\Scripts\Activate.ps1

# Installer/Mettre à jour les dépendances
pip install -r backend/requirements.txt
```

---

## 🚀 Utilisation des APIs

### Démarrer le Serveur Backend

```powershell
cd c:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Le serveur démarre sur : http://localhost:8000

Documentation interactive : http://localhost:8000/docs

---

## 📊 Exemples de Requêtes

### 1. Obtenir un Cours d'Action (Multi-API avec Fallback)

**Endpoint :** `GET /api/market/quote/{symbol}`

```bash
# Via l'API par défaut (yfinance avec fallback automatique)
curl -X GET "http://localhost:8000/api/market/quote/AAPL" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "symbol": "AAPL",
  "price": 175.43,
  "change": 2.15,
  "change_percent": 1.24,
  "volume": 54321000,
  "timestamp": "2026-03-01T10:30:00"
}
```

### 2. Actions Tunisiennes (BVMT)

**Endpoint :** `GET /api/market/tunisian/stocks`

```bash
curl -X GET "http://localhost:8000/api/market/tunisian/stocks" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "stocks": [
    {
      "symbol": "BIAT.TN",
      "name": "Banque Internationale Arabe de Tunisie",
      "sector": "Banking",
      "currency": "TND"
    },
    {
      "symbol": "STB.TN",
      "name": "Société Tunisienne de Banque",
      "sector": "Banking",
      "currency": "TND"
    },
    {
      "symbol": "TT.TN",
      "name": "Tunisie Télécom",
      "sector": "Telecom",
      "currency": "TND"
    }
  ],
  "count": 12
}
```

### 3. Cours d'une Action Tunisienne

**Endpoint :** `GET /api/market/tunisian/quote/{symbol}`

```bash
curl -X GET "http://localhost:8000/api/market/tunisian/quote/BIAT.TN" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "symbol": "BIAT.TN",
  "price": 96.240,
  "change": 0.740,
  "change_percent": 0.78,
  "volume": 125430,
  "timestamp": "2026-03-01T11:00:00"
}
```

### 4. Indice TUNINDEX (Bourse de Tunis)

**Endpoint :** `GET /api/market/tunisian/index`

```bash
curl -X GET "http://localhost:8000/api/market/tunisian/index" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "name": "TUNINDEX",
  "value": 8267.45,
  "change": 17.45,
  "change_percent": 0.21,
  "timestamp": "2026-03-01T11:00:00",
  "market_cap": "18.5B TND",
  "volume": 8543210
}
```

### 5. Taux de Change TND (Dinar Tunisien)

**Endpoint :** `GET /api/market/forex/tnd`

```bash
curl -X GET "http://localhost:8000/api/market/forex/tnd" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "base_currency": "TND",
  "rates": {
    "TND/USD": 0.3215,
    "TND/EUR": 0.2985,
    "TND/GBP": 0.2598,
    "TND/CHF": 0.2876
  },
  "timestamp": "2026-03-01T11:00:00"
}
```

### 6. Taux de Change Personnalisé (ex: TND → EUR)

**Endpoint :** `GET /api/market/forex/{from}/{to}`

```bash
curl -X GET "http://localhost:8000/api/market/forex/TND/EUR" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "from_currency": "TND",
  "to_currency": "EUR",
  "exchange_rate": 0.2985,
  "timestamp": "2026-03-01T11:00:00",
  "bid_price": 0.2983,
  "ask_price": 0.2987
}
```

### 7. Actualités Financières (via Finnhub)

**Endpoint :** `GET /api/market/news?symbol=AAPL&limit=5`

```bash
curl -X GET "http://localhost:8000/api/market/news?symbol=AAPL&limit=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
[
  {
    "id": "12345",
    "title": "Apple dévoile son nouveau iPhone",
    "summary": "Apple a annoncé aujourd'hui le lancement...",
    "source": "Reuters",
    "url": "https://...",
    "published_at": "2026-03-01T09:30:00",
    "sentiment": "positive",
    "image": "https://..."
  }
]
```

### 8. Sentiment de Marché

**Endpoint :** `GET /api/market/sentiment/{symbol}`

```bash
curl -X GET "http://localhost:8000/api/market/sentiment/AAPL" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
{
  "symbol": "AAPL",
  "sentiment_score": 0.75,
  "bullish_percent": 68.5,
  "bearish_percent": 31.5,
  "buzz": {
    "articlesInLastWeek": 145,
    "weeklyAverage": 120
  },
  "timestamp": "2026-03-01T11:00:00"
}
```

### 9. Calendrier Économique

**Endpoint :** `GET /api/market/calendar`

```bash
curl -X GET "http://localhost:8000/api/market/calendar" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Réponse :**
```json
[
  {
    "id": "1",
    "date": "2026-03-01T14:30:00",
    "country": "US",
    "event": "Non-Farm Payrolls",
    "impact": "high",
    "forecast": "200K",
    "previous": "180K",
    "actual": null
  },
  {
    "id": "4",
    "date": "2026-03-04T10:00:00",
    "country": "TN",
    "event": "Tunisie - Taux Directeur BCT",
    "impact": "high",
    "forecast": "8.00%",
    "previous": "8.00%",
    "actual": null
  }
]
```

### 10. Passer un Ordre de Trading (Simulation)

**Endpoint :** `POST /api/trading/orders`

```bash
curl -X POST "http://localhost:8000/api/trading/orders" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BIAT.TN",
    "side": "BUY",
    "order_type": "MARKET",
    "quantity": 10
  }'
```

**Réponse :**
```json
{
  "id": 123,
  "symbol": "BIAT.TN",
  "side": "BUY",
  "order_type": "MARKET",
  "quantity": 10,
  "price": 96.240,
  "status": "FILLED",
  "filled_quantity": 10,
  "average_price": 96.240,
  "commission": 9.62,
  "total_cost": 971.62,
  "created_at": "2026-03-01T11:05:00",
  "filled_at": "2026-03-01T11:05:01"
}
```

---

## 🔍 Dépannage

### Erreur : "Alpha Vantage API key not configured"

**Solution :**
1. Vérifiez que votre clé est bien dans le fichier `.env`
2. Redémarrez le serveur backend
3. Vérifiez que la clé est valide sur https://www.alphavantage.co/

### Erreur : "Rate limit exceeded"

**Cause :** Vous avez dépassé les limites gratuites de l'API.

**Solutions :**
- Alpha Vantage : Attendez quelques minutes (limite : 5 requêtes/minute)
- Finnhub : Attendez 1 minute (limite : 60 requêtes/minute)
- Le système bascule automatiquement sur une autre API (fallback)

### Erreur : "No data found for symbol"

**Solutions :**
1. Vérifiez que le symbole est correct (ex: `AAPL` pour Apple, `BIAT.TN` pour BIAT)
2. Pour les actions tunisiennes, utilisez l'endpoint `/tunisian/quote/{symbol}`
3. Essayez avec une autre API : `/quote/{symbol}/multi-api?api=alpha_vantage`

### Les actualités ne s'affichent pas

**Solutions :**
1. Vérifiez votre clé Finnhub dans le fichier `.env`
2. Le système bascule automatiquement sur Yahoo Finance si Finnhub échoue
3. Vérifiez les logs du serveur pour plus de détails

---

## 📈 Prochaines Étapes

1. ✅ **Configurer les clés API** (vous venez de le faire !)
2. 🎨 **Tester les endpoints** via http://localhost:8000/docs
3. 💼 **Créer un compte utilisateur** et commencer à trader (simulation)
4. 📊 **Ajouter des actions à votre watchlist**
5. 🚀 **Explorer le dashboard frontend** (si configuré)

---

## 🆘 Support

Si vous rencontrez des problèmes :

1. **Vérifiez les logs** du serveur backend dans le terminal
2. **Consultez la documentation API** interactive : http://localhost:8000/docs
3. **Vérifiez les limites** de vos clés API sur les sites officiels
4. **Testez vos clés** directement avec curl ou Postman

---

## ⚖️ Avertissement Légal

**IMPORTANT :**
- Cette plateforme est une **SIMULATION** de trading (paper trading)
- **Aucune transaction réelle** n'est effectuée
- **Aucune connexion** à un broker réel
- Les données sont fournies **à titre éducatif uniquement**
- Ne prenez pas de décisions d'investissement basées uniquement sur ces données
- Consultez toujours un conseiller financier professionnel

---

## 📚 Ressources Utiles

- **Alpha Vantage** : https://www.alphavantage.co/documentation/
- **Finnhub** : https://finnhub.io/docs/api
- **Twelve Data** : https://twelvedata.com/docs
- **BVMT** (Bourse de Tunis) : https://www.bvmt.com.tn/
- **BCT** (Banque Centrale de Tunisie) : http://www.bct.gov.tn/

---

**Bon Trading ! 🚀📈**

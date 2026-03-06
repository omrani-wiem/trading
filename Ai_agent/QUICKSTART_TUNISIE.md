# ⚡ Démarrage Rapide - Trading Tunisien

## 🎯 Résumé en 30 secondes

Votre plateforme de simulation trading est maintenant équipée de :
- ✅ Support complet du marché tunisien (BVMT)
- ✅ 12 actions tunisiennes (BIAT, STB, TT, etc.)
- ✅ Taux de change TND (Dinar Tunisien)
- ✅ 3 APIs gratuites intégrées
- ✅ Simulation de trading 100% réaliste

---

## 🚀 3 Étapes pour Démarrer

### 1️⃣ Obtenir les Clés API (10 minutes)

**Alpha Vantage** (OBLIGATOIRE - pour TND) :
```
🔗 https://www.alphavantage.co/support/#api-key
📧 Remplir formulaire → Clé instantanée
```

**Finnhub** (Recommandé - pour actualités) :
```
🔗 https://finnhub.io/register
📧 Créer compte → Dashboard → Copier clé
```

### 2️⃣ Configurer le Fichier .env

```powershell
cd c:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\backend
Copy-Item .env.example .env
code .env
```

Dans `.env`, remplacez :
```env
ALPHA_VANTAGE_API_KEY=VOTRE_CLÉ_ICI
FINNHUB_API_KEY=VOTRE_CLÉ_ICI
```

### 3️⃣ Démarrer le Serveur

```powershell
& c:\Users\omran\OneDrive\Desktop\IHEC\.venv\Scripts\Activate.ps1
cd c:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\backend
uvicorn app.main:app --reload
```

**✅ C'est tout !** Ouvrez : http://localhost:8000/docs

---

## 📊 Tester Immédiatement

### Via le Navigateur
Ouvrez : http://localhost:8000/docs

### Via le Script de Test
```powershell
python backend/test_tunisian_api.py
```

---

## 🇹🇳 Nouveaux Endpoints Disponibles

| Endpoint | Description |
|----------|-------------|
| `GET /api/market/tunisian/stocks` | Liste des 12 actions tunisiennes |
| `GET /api/market/tunisian/quote/BIAT.TN` | Prix de la BIAT |
| `GET /api/market/tunisian/index` | Indice TUNINDEX |
| `GET /api/market/forex/tnd` | Taux TND/USD, TND/EUR, etc. |
| `GET /api/market/forex/TND/EUR` | Taux TND → EUR spécifique |
| `GET /api/market/news` | Actualités financières |
| `GET /api/market/calendar` | Calendrier économique |
| `GET /api/market/sentiment/AAPL` | Sentiment de marché |

---

## 📚 Documentation Complète

- **[README_TUNISIE.md](README_TUNISIE.md)** - Vue d'ensemble complète
- **[GUIDE_API.md](GUIDE_API.md)** - Guide pas à pas avec exemples
- **[API_TRADING_TUNISIE.md](API_TRADING_TUNISIE.md)** - Documentation technique

---

## 💡 Exemple Rapide

### 1. Créer un compte
```bash
POST http://localhost:8000/api/auth/register
{
  "email": "test@example.com",
  "password": "motdepasse123",
  "full_name": "Test User"
}
```

### 2. Se connecter
```bash
POST http://localhost:8000/api/auth/login
{
  "username": "test@example.com",
  "password": "motdepasse123"
}
→ Copier le token reçu
```

### 3. Acheter des actions BIAT (simulation)
```bash
POST http://localhost:8000/api/trading/orders
Authorization: Bearer VOTRE_TOKEN
{
  "symbol": "BIAT.TN",
  "side": "BUY",
  "order_type": "MARKET",
  "quantity": 10
}
```

**🎉 Vous venez d'acheter 10 actions BIAT (simulées) !**

---

## ❓ Aide Rapide

### Le serveur ne démarre pas ?
```powershell
# Réinstaller les dépendances
pip install -r backend/requirements.txt
```

### "API key not configured" ?
- Vérifiez `.env` dans `backend/`
- Redémarrez le serveur

### Besoin d'aide ?
- Documentation : http://localhost:8000/docs
- Logs serveur : terminal où `uvicorn` tourne

---

## 🎯 Prochaine Étape

Personnalisez le frontend React dans `frontend/` pour afficher :
- Dashboard avec actions tunisiennes
- Graphiques en temps réel
- Portefeuille utilisateur
- Historique des ordres

---

**🚀 Bon Trading Simulé !**

**💡 Astuce** : Gardez toujours ce fichier ouvert pour référence rapide.

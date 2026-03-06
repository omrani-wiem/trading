# 🔐 Guide de Connexion - Problème d'Authentification Résolu

## ✅ Utilisateurs de Test Disponibles

Votre base de données contient déjà un utilisateur de test prêt à l'emploi :

### 👤 Utilisateur Test
- **Email**: `test@example.com`
- **Mot de passe**: `password123`
- **Solde**: 10,000 TND
- **Status**: Actif et vérifié

## 🚀 Comment se connecter

### Option 1 : Via le Frontend (Recommandé)

1. Ouvrez votre navigateur et allez sur : **http://localhost:3000**

2. Sur la page de connexion, entrez:
   ```
   Email/Username: test@example.com
   Mot de passe: password123
   ```

3. Cliquez sur "Se connecter"

### Option 2 : Via l'API directement

Vous pouvez tester l'authentification via Swagger UI:

1. Allez sur : **http://localhost:8000/docs**

2. Trouvez l'endpoint `POST /api/auth/login`

3. Cliquez sur "Try it out"

4. Dans le corps de la requête, entrez:
   ```json
   {
     "username": "test@example.com",
     "password": "password123"
   }
   ```

5. Cliquez sur "Execute"

6. Vous devriez recevoir un token JWT dans la réponse:
   ```json
   {
     "access_token": "eyJ0eXAiOiJKV1QiLCJhbG...",
     "token_type": "bearer"
   }
   ```

### Option 3 : Via cURL

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test@example.com",
    "password": "password123"
  }'
```

## 📝 Créer un Nouveau Compte

Si vous voulez créer un nouveau compte :

### Via Swagger UI (http://localhost:8000/docs)

1. Trouvez `POST /api/auth/register`

2. Entrez vos informations:
   ```json
   {
     "email": "votre@email.com",
     "username": "votre_username",
     "password": "votre_mot_de_passe",
     "full_name": "Votre Nom Complet"
   }
   ```

### Via le Frontend

1. Sur la page de connexion, cliquez sur "Créer un compte"
2. Remplissez le formulaire d'inscription
3. Validez

## 🔧 Diagnostic des Problèmes d'Authentification

### Problème: "Identifiants invalides"

**Solutions:**
- ✅ Vérifiez que vous utilisez le bon email: `test@example.com`
- ✅ Vérifiez le mot de passe: `password123` (sensible à la casse)
- ✅ Assurez-vous que le backend est démarré sur http://localhost:8000
- ✅ Vérifiez la console du navigateur pour les erreurs CORS

### Problème: "Erreur de connexion au serveur"

**Solutions:**
- ✅ Vérifiez que le backend est actif:
  ```bash
  curl http://localhost:8000/
  ```
  
- ✅ Redémarrez le backend si nécessaire:
  ```bash
  cd Ai_agent\backend
  python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
  ```

### Problème: "Token expiré"

**Solution:**
- Les tokens JWT expirent après 30 minutes
- Reconnectez-vous pour obtenir un nouveau token

### Problème: "CORS Error"

**Solution:**
- Le backend est configuré pour accepter les requêtes du frontend
- Si le problème persiste, vérifiez dans `backend/app/config/settings.py`:
  ```python
  CORS_ORIGINS = ["http://localhost:3000", "http://localhost:5173"]
  ```

## 🧪 Test Manuel de l'API

Pour vérifier que l'authentification fonctionne:

```bash
# 1. Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test@example.com","password":"password123"}'

# Réponse attendue:
# {"access_token":"eyJ0eXAi...","token_type":"bearer"}

# 2. Copier le token et l'utiliser pour une requête authentifiée
curl -X GET http://localhost:8000/api/trading/account \
  -H "Authorization: Bearer VOTRE_TOKEN_ICI"

# Réponse attendue:
# {
#   "account_balance": 10000.0,
#   "available_balance": 10000.0,
#   "margin_used": 0.0,
#   ...
# }
```

## 📊 Vérification de la Base de Données

Pour voir tous les utilisateurs dans la base de données:

```python
# Dans un terminal Python
cd Ai_agent\backend
python

>>> from app.config.database import SessionLocal
>>> from app.models.models import User
>>> db = SessionLocal()
>>> users = db.query(User).all()
>>> for user in users:
...     print(f"Email: {user.email}, Username: {user.username}, Active: {user.is_active}")
>>> db.close()
```

## 🎯 Prochaines Étapes

Une fois connecté, vous pouvez:

1. ✅ Consulter votre dashboard
2. ✅ Voir les données de marché (actions tunisiennes + internationales)
3. ✅ Placer des ordres de trading (simulation)
4. ✅ Utiliser les outils d'analyse technique (RSI, MACD, etc.)
5. ✅ Configurer des alertes de prix
6. ✅ Utiliser le screener d'actions
7. ✅ Analyser votre performance

## 🆘 Support

Si le problème persiste:

1. Vérifiez les logs du backend dans le terminal
2. Ouvrez la console développeur du navigateur (F12)
3. Consultez l'onglet "Network" pour voir les requêtes HTTP
4. Vérifiez que `.env` contient les bonnes configurations

---

**💡 Astuce**: Pour un démarrage rapide, utilisez les identifiants de test fournis ci-dessus. Le compte est déjà configuré avec un solde de 10,000 TND prêt pour le trading simulé !

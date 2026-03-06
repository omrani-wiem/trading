# Guide d'utilisation - Plateforme de Trading

## ✅ Problème résolu

L'authentification fonctionne maintenant correctement ! Les problèmes suivants ont été résolus :

1. ✅ Installation des dépendances Python dans le bon environnement virtuel
2. ✅ Correction de l'incompatibilité bcrypt/passlib  
3. ✅ Configuration de la base de données SQLite
4. ✅ Tests d'authentification réussis

## 🚀 Lancement du projet

### Méthode simple :
```
Double-cliquez sur start.bat
```

### Méthode manuelle :

**Backend :**
```bash
cd C:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent
venv\Scripts\activate
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Frontend :**
```bash
cd C:\Users\omran\OneDrive\Desktop\IHEC\Ai_agent\frontend
npm run dev
```

## 📡 URLs d'accès

- **Backend API** : http://localhost:8000
- **Documentation API (Swagger)** : http://localhost:8000/docs
- **Frontend** : http://localhost:3000 (après démarrage du frontend)

## 🔐 Test de l'authentification

### 1. Inscription
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user1@test.com","password":"Pass123!","full_name":"User One"}'
```

### 2. Connexion
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user1&password=Pass123!"
```

### 3. Obtenir les informations de l'utilisateur
```bash
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer VOTRE_TOKEN_ICI"
```

## ✨ Fonctionnalités disponibles

- ✅ **Authentification JWT** - Inscription, connexion, tokens sécurisés
- ✅ **Gestion des utilisateurs** - Profils, vérification KYC
- ✅ **Trading en temps réel** - Ordres market, limit, stop-loss
- ✅ **Données de marché** - Cotations en temps réel via WebSocket
- ✅ **Analyse technique** - Indicateurs (RSI, MACD, etc.)
- ✅ **Conformité réglementaire** - AMF & FCA compliant

## 🔧 Technologies utilisées

**Backend :**
- FastAPI 0.133.1
- SQLAlchemy 2.0.47
- Pydantic 2.12.5
- Python-JOSE (JWT)
- Passlib + Bcrypt 4.3.0
- PyOTP (2FA)

**Frontend :**
- React + Vite
- TailwindCSS
- Axios

## 📝 Notes importantes

1. **Base de données** : SQLite (fichier `trading_platform.db` dans le dossier backend)
2. **Python requis** : Python 3.14.3 (installé)
3. **Environnement virtuel** : `Ai_agent/venv` (déjà configuré)
4. **Port backend** : 8000 (localhost uniquement pour éviter les problèmes de permissions)

## 🐛 Dépannage

**Si le serveur ne démarre pas :**
- Vérifiez que le port 8000 n'est pas déjà utilisé
- Redémarrez l'environnement virtuel

**Si l'authentification échoue :**
- Vérifiez que bcrypt 4.3.0 est installé (pas 5.x)
- Consultez les logs du serveur pour plus de détails

## 📞 Support

Pour toute question, consultez la documentation API à http://localhost:8000/docs

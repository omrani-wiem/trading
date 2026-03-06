# 🚀 GUIDE D'INSTALLATION ET DE LANCEMENT

## ⚠️ PRÉREQUIS

### 1. Installer Python (SI PAS DÉJÀ INSTALLÉ)

**Python n'est pas détecté sur votre système !**

👉 **Téléchargez Python 3.10 ou supérieur:**
https://www.python.org/downloads/

⚠️ **IMPORTANT lors de l'installation:**
- ✅ **Cochez "Add Python to PATH"** (crucial!)
- ✅ Cochez "Install pip"
- ✅ Utilisez "Install Now"

**Vérification après installation:**
```powershell
python --version
# Devrait afficher: Python 3.x.x
```

Si ça ne fonctionne pas, redémarrez votre ordinateur.

### 2. Node.js (✅ DÉJÀ INSTALLÉ - v22.17.1)

Parfait! Node.js est déjà installé.

---

## 🎯 INSTALLATION AUTOMATIQUE (RECOMMANDÉ)

### Option 1: Script Automatique

Double-cliquez sur: **`install.bat`**

Ce script va:
1. Vérifier Python et Node.js
2. Installer toutes les dépendances backend
3. Installer toutes les dépendances frontend
4. Confirmer que tout est prêt

---

## 🚀 LANCEMENT DE LA PLATEFORME

### Option 1: Script Automatique (RECOMMANDÉ)

Double-cliquez sur: **`start.bat`**

Ce script va:
1. Lancer le backend (Port 8000)
2. Lancer le frontend (Port 3000)
3. Ouvrir deux fenêtres de terminal séparées

### Option 2: Lancement Manuel

**Terminal 1 - Backend:**
```powershell
cd backend
python -m pip install -r requirements.txt
python -m app.main
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

---

## 🌐 ACCÈS À LA PLATEFORME

Une fois les serveurs démarrés:

- **Frontend (Interface Utilisateur):** http://localhost:3000
- **Backend API:** http://localhost:8000
- **Documentation API Interactive:** http://localhost:8000/docs
- **Documentation Alternative:** http://localhost:8000/redoc

---

## 📝 PREMIER UTILISATEUR

1. Ouvrez http://localhost:3000
2. Cliquez sur **"Inscription"**
3. Remplissez le formulaire:
   - Email: votre@email.com
   - Nom d'utilisateur: votre_nom
   - Mot de passe: ********
4. Cliquez sur **"S'inscrire"**
5. Vous serez automatiquement connecté!

**Compte démo:**
- Solde initial: $10,000
- Tous les types d'ordres disponibles
- Données de marché en temps réel

---

## ❌ DÉPANNAGE

### Problème: Python non reconnu

**Solution:**
1. Vérifiez que Python est installé
2. Redémarrez votre ordinateur
3. Ouvrez un nouveau terminal PowerShell
4. Tapez: `python --version`

Si ça ne marche toujours pas:
- Réinstallez Python
- **Cochez absolument "Add Python to PATH"**

### Problème: Port déjà utilisé

**Backend (8000):**
```powershell
# Trouver le processus
netstat -ano | findstr :8000
# Tuer le processus (remplacez PID)
taskkill /PID <numero> /F
```

**Frontend (3000):**
```powershell
# Trouver le processus
netstat -ano | findstr :3000
# Tuer le processus
taskkill /PID <numero> /F
```

### Problème: Erreur d'installation npm

```powershell
cd frontend
npm cache clean --force
npm install
```

### Problème: Erreur d'installation pip

```powershell
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

## 🔧 CONFIGURATION AVANCÉE

### Changer le Port Backend

Éditez `backend/app/main.py`:
```python
uvicorn.run("app.main:app", host="0.0.0.0", port=9000)
```

### Changer le Port Frontend

Éditez `frontend/vite.config.js`:
```javascript
server: {
  port: 4000,
}
```

### Utiliser PostgreSQL au lieu de SQLite

Éditez `backend/.env`:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/trading_platform
```

---

## ✅ VÉRIFICATION QUE TOUT FONCTIONNE

### Backend en cours d'exécution:
```powershell
curl http://localhost:8000
```
Devrait retourner un JSON avec le statut de l'API.

### Frontend en cours d'exécution:
Ouvrez http://localhost:3000 dans votre navigateur.

### Base de données créée:
Fichier `backend/trading_platform.db` devrait exister.

---

## 🎊 C'EST PARTI!

Votre plateforme de trading est maintenant prête à l'emploi avec:

✅ Authentification sécurisée (2FA disponible)  
✅ Trading en temps réel  
✅ Graphiques interactifs  
✅ Analyse technique complète  
✅ Backtest de stratégies  
✅ Calendrier économique  
✅ Actualités financières  
✅ Régulation AMF/FCA  

**Bon trading! 📈🚀**

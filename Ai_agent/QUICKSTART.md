# Guide de démarrage rapide

## Démarrage automatique

### Windows

**Backend:**
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

**Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

### Linux/Mac

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Configuration Base de Données

1. Installer PostgreSQL
2. Créer une base de données:
```sql
CREATE DATABASE trading_platform;
```

3. Mettre à jour le fichier `.env` dans le backend:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/trading_platform
```

## Premier Utilisateur

1. Aller sur http://localhost:3000
2. Cliquer sur "Inscription"
3. Remplir le formulaire
4. Se connecter avec les identifiants

## URLs Importantes

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentation API: http://localhost:8000/docs
- Documentation Alternative: http://localhost:8000/redoc

## Tests

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend
npm test
```

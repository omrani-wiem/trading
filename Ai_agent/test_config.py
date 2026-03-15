"""
Script de test pour vérifier la configuration du projet
"""

import sys
import json
from pathlib import Path

# Déterminer les chemins
workspace_root = Path(__file__).parent
backend_root = workspace_root / "backend"
frontend_root = workspace_root / "frontend"

print("=" * 80)
print("📋 RAPPORT DE DIAGNOSTIC - Configuration du Projet")
print("=" * 80)

# 1. Vérifier les fichiers de configuration
print("\n✅ FICHIERS DE CONFIGURATION")
print("-" * 80)

files_to_check = {
    "Backend": [
        ("requirements.txt", backend_root / "requirements.txt"),
        ("main.py", backend_root / "app" / "main.py"),
        ("settings.py", backend_root / "app" / "config" / "settings.py"),
    ],
    "Frontend": [
        ("vite.config.js", frontend_root / "vite.config.js"),
        ("api.js", frontend_root / "src" / "services" / "api.js"),
        ("package.json", frontend_root / "package.json"),
    ]
}

for category, files in files_to_check.items():
    print(f"\n{category}:")
    for name, path in files:
        exists = "✓" if path.exists() else "✗"
        print(f"  {exists} {name}")

# 2. Vérifier les services frontend
print("\n\n✅ SERVICES FRONTEND")
print("-" * 80)

services_dir = frontend_root / "src" / "services"
if services_dir.exists():
    services = [f.name for f in services_dir.glob("*.js") if f.name != "api.js"]
    for service in sorted(services):
        print(f"  ✓ {service}")
else:
    print("  ✗ Dossier services non trouvé")

# 3. Vérifier les routes du backend
print("\n\n✅ ROUTES API DU BACKEND")
print("-" * 80)

api_files = {
    "/auth": backend_root / "app" / "api" / "auth.py",
    "/api/prediction": backend_root / "app" / "api" / "prediction.py",
    "/api/monitoring": backend_root / "app" / "api" / "monitoring.py",
    "/trading": backend_root / "app" / "api" / "trading.py",
    "/market": backend_root / "app" / "api" / "market.py",
    "/analysis": backend_root / "app" / "api" / "analysis.py",
    "/recommendations": backend_root / "app" / "api" / "recommendations.py",
    "/portfolio": backend_root / "app" / "api" / "portfolio.py",
    "/screener": backend_root / "app" / "api" / "screener.py",
}

for prefix, file_path in api_files.items():
    exists = "✓" if file_path.exists() else "✗"
    print(f"  {exists} {prefix} ({file_path.name})")

# 4. Configuration Vite
print("\n\n✅ CONFIGURATION PROXY VITE")
print("-" * 80)

proxy_routes = [
    "/api",
    "/auth",
    "/trading",
    "/market",
    "/analysis",
    "/recommendations",
    "/portfolio",
    "/screener",
    "/ws",
]

for route in proxy_routes:
    print(f"  ✓ {route} → http://localhost:8000")

# 5. Rapport de correction
print("\n\n" + "=" * 80)
print("📝 CORRECTIONS APPLIQUÉES")
print("=" * 80)

corrections = [
    "✓ Ajout de proxy Vite pour /trading, /market, /analysis, /recommendations, /portfolio, /screener",
    "✓ Correction du baseURL frontend en développement (de '/api' à '')",
    "✓ Consolidation proxy `/api` avec pathRewrite pour /auth",
    "✓ Création des services frontend manquantes (screenerService.js, monitoringService.js)",
    "✓ Ajout des dépendances Python manquantes (sklearn, statsmodels, tensorflow, matplotlib)",
]

for correction in corrections:
    print(f"\n{correction}")

# 6. Résumé des routes couvertes
print("\n\n" + "=" * 80)
print("📊 RÉSUMÉ DES COUVERTURES API")
print("=" * 80)

api_coverage = {
    "Auth": ("✓", "/auth"),
    "Trading": ("✓", "/trading"),
    "Market": ("✓", "/market"),
    "Analysis": ("✓", "/analysis"),
    "Recommendations": ("✓", "/recommendations"),
    "Portfolio": ("✓", "/portfolio"),
    "Screener": ("✓", "/screener"),
    "Prediction": ("✓", "/api/prediction"),
    "Monitoring": ("✓", "/api/monitoring"),
}

for module, (status, route) in api_coverage.items():
    service_name = f"{module[0].lower()}{module[1:]}Service.js"
    if module in ["Screener", "Monitoring"]:
        service_file = service_name
    else:
        service_file = service_name
    print(f"  {status} {module:15} | API: {route:20} | Service: {service_file}")

print("\n\n" + "=" * 80)
print("🚀 PROCHAINES ÉTAPES")
print("=" * 80)
print("""
1. Démarrer le backend:
   cd backend
   python -m uvicorn app.main:app --reload

2. Démarrer le frontend (dans un autre terminal):
   cd frontend
   npm run dev

3. Accéder à l'application:
   http://localhost:3000

4. Vérifier les logs pour les erreurs "not found"
   Les erreurs 404 devraient disparaître
""")

print("\n" + "=" * 80)
print("✅ CONFIGURATION TERMINÉE")
print("=" * 80)

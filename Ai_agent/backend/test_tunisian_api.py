"""
Script de test pour vérifier les APIs de trading tunisien
Exécutez ce script pour tester toutes les nouvelles fonctionnalités
"""

import asyncio
import httpx
from datetime import datetime


# Configuration
BASE_URL = "http://localhost:8000"
# Vous devez d'abord vous connecter et obtenir un token
# Pour ce test, remplacez par votre vrai token après login
AUTH_TOKEN = "your_auth_token_here"


async def test_apis():
    """Teste toutes les nouvelles fonctionnalités API"""
    
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 60)
        print("🧪 TEST DES APIS DE TRADING TUNISIEN")
        print("=" * 60)
        print()
        
        # Test 1: Obtenir la liste des actions tunisiennes
        print("1️⃣ Test: Liste des actions tunisiennes (BVMT)")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/tunisian/stocks",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès! {data['count']} actions disponibles:")
                for stock in data['stocks'][:5]:  # Afficher les 5 premières
                    print(f"   - {stock['symbol']}: {stock['name']} ({stock['sector']})")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 2: Cours d'une action tunisienne (BIAT)
        print("2️⃣ Test: Cours de la BIAT (Banque)")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/tunisian/quote/BIAT.TN",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   Symbole: {data['symbol']}")
                print(f"   Prix: {data['price']} TND")
                print(f"   Variation: {data['change']:+.3f} ({data['change_percent']:+.2f}%)")
                print(f"   Volume: {data['volume']:,}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 3: Indice TUNINDEX
        print("3️⃣ Test: Indice TUNINDEX de la BVMT")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/tunisian/index",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   Indice: {data['name']}")
                print(f"   Valeur: {data['value']:.2f}")
                print(f"   Variation: {data['change']:+.2f} ({data['change_percent']:+.2f}%)")
                print(f"   Cap. boursière: {data['market_cap']}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 4: Taux de change TND
        print("4️⃣ Test: Taux de change du Dinar Tunisien (TND)")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/forex/tnd",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   Base: {data['base_currency']}")
                for pair, rate in data['rates'].items():
                    print(f"   {pair}: {rate:.4f}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 5: Taux de change spécifique TND/EUR
        print("5️⃣ Test: Taux de change TND → EUR")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/forex/TND/EUR",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   {data['from_currency']} → {data['to_currency']}")
                print(f"   Taux: {data['exchange_rate']:.4f}")
                print(f"   Bid: {data['bid_price']:.4f}")
                print(f"   Ask: {data['ask_price']:.4f}")
            else:
                print(f"❌ Erreur: {response.status_code} - Vérifiez votre clé Alpha Vantage")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 6: Cours d'une action US (avec fallback multi-API)
        print("6️⃣ Test: Cours Apple (AAPL) avec multi-API")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/quote/AAPL",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   Symbole: {data['symbol']}")
                print(f"   Prix: ${data['price']:.2f}")
                print(f"   Variation: {data['change']:+.2f} ({data['change_percent']:+.2f}%)")
                print(f"   Volume: {data['volume']:,}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 7: Actualités financières
        print("7️⃣ Test: Actualités financières (marché général)")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/news?limit=3",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès! {len(data)} articles:")
                for i, article in enumerate(data, 1):
                    print(f"   {i}. {article['title'][:60]}...")
                    print(f"      Source: {article['source']}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 8: Calendrier économique
        print("8️⃣ Test: Calendrier économique")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/calendar",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès! {len(data)} événements:")
                for event in data[:3]:  # Afficher les 3 premiers
                    impact_emoji = "🔴" if event['impact'] == "high" else "🟡" if event['impact'] == "medium" else "🟢"
                    print(f"   {impact_emoji} {event['country']}: {event['event']}")
                    print(f"      Prévision: {event['forecast']} | Précédent: {event['previous']}")
            else:
                print(f"❌ Erreur: {response.status_code}")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        # Test 9: Sentiment de marché
        print("9️⃣ Test: Sentiment de marché (AAPL)")
        print("-" * 60)
        try:
            response = await client.get(
                f"{BASE_URL}/api/market/sentiment/AAPL",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Succès!")
                print(f"   Symbole: {data['symbol']}")
                print(f"   Score de sentiment: {data['sentiment_score']:.2f}")
                print(f"   Haussier: {data['bullish_percent']:.1f}%")
                print(f"   Baissier: {data['bearish_percent']:.1f}%")
            else:
                print(f"❌ Erreur: {response.status_code} - Nécessite clé Finnhub")
        except Exception as e:
            print(f"❌ Exception: {e}")
        print()
        
        print("=" * 60)
        print("✅ Tests terminés!")
        print("=" * 60)


async def login_and_get_token():
    """Se connecter et obtenir un token d'authentification"""
    print("🔐 Connexion à l'API...")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Remplacez par vos vrais identifiants
        response = await client.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": "test@example.com",
                "password": "testpassword"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            print(f"✅ Connexion réussie!")
            print(f"Token: {token[:20]}...")
            return token
        else:
            print(f"❌ Échec de connexion: {response.status_code}")
            print("Créez un compte d'abord ou vérifiez vos identifiants")
            return None


async def main():
    """Point d'entrée principal"""
    print()
    print("🚀 SCRIPT DE TEST - APIs de Trading Tunisien")
    print()
    
    # Option 1: Se connecter automatiquement
    # token = await login_and_get_token()
    # if token:
    #     global AUTH_TOKEN
    #     AUTH_TOKEN = token
    #     await test_apis()
    
    # Option 2: Utiliser un token existant
    if AUTH_TOKEN == "your_auth_token_here":
        print("⚠️  ATTENTION: Veuillez configurer AUTH_TOKEN dans le script")
        print()
        print("Étapes:")
        print("1. Créez un compte via POST /api/auth/register")
        print("2. Connectez-vous via POST /api/auth/login")
        print("3. Copiez le token reçu")
        print("4. Remplacez AUTH_TOKEN dans ce script")
        print("5. Relancez le script")
        print()
        print("Ou décommentez la section login_and_get_token() ci-dessus")
    else:
        await test_apis()


if __name__ == "__main__":
    asyncio.run(main())

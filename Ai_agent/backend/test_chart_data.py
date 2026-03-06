"""
Test script pour vérifier l'endpoint chart-data
"""
import sys
sys.path.insert(0, '.')

import asyncio
from app.services.market_service import MarketDataService
from app.services.technical_analysis_service import TechnicalAnalysisService
import pandas as pd

async def test_chart_data():
    print("🧪 Test de l'endpoint chart-data...")
    
    try:
        # 1. Récupérer les données de marché
        print("\n1️⃣ Récupération des données de marché...")
        data = await MarketDataService.get_historical_data("AAPL", "1d", "1mo")
        print(f"   ✅ Données récupérées: {len(data.candles)} chandeliers")
        
        # 2. Convertir en DataFrame
        print("\n2️⃣ Conversion en DataFrame...")
        df = pd.DataFrame([{
            'timestamp': c.timestamp,
            'open': c.open,
            'high': c.high,
            'low': c.low,
            'close': c.close,
            'volume': c.volume
        } for c in data.candles])
        df.set_index('timestamp', inplace=True)
        print(f"   ✅ DataFrame créé: {len(df)} lignes")
        print(f"   Colonnes: {df.columns.tolist()}")
        
        # 3. Calculer les indicateurs
        print("\n3️⃣ Calcul des indicateurs...")
        df_with_indicators = TechnicalAnalysisService.calculate_indicators_from_df(df)
        print(f"   ✅ Indicateurs calculés")
        print(f"   Colonnes: {df_with_indicators.columns.tolist()}")
        
        # 4. Préparer les données pour le graphique
        print("\n4️⃣ Préparation des données pour le graphique...")
        chart_data = []
        for idx, row in df_with_indicators.head(5).iterrows():  # Tester les 5 premières lignes
            # Gérer les noms de colonnes
            open_col = 'Open' if 'Open' in row.index else 'open'
            high_col = 'High' if 'High' in row.index else 'high'
            low_col = 'Low' if 'Low' in row.index else 'low'
            close_col = 'Close' if 'Close' in row.index else 'close'
            volume_col = 'Volume' if 'Volume' in row.index else 'volume'
            
            chart_data.append({
                "timestamp": idx.isoformat(),
                "open": float(row[open_col]),
                "high": float(row[high_col]),
                "low": float(row[low_col]),
                "close": float(row[close_col]),
                "volume": float(row[volume_col]),
                "RSI": float(row['RSI']) if pd.notna(row['RSI']) else None,
                "SMA_20": float(row['SMA_20']) if pd.notna(row['SMA_20']) else None,
            })
        
        print(f"   ✅ {len(chart_data)} points de données préparés")
        print(f"\n   Premier point: {chart_data[0]}")
        
        print("\n✅ Test réussi! L'endpoint devrait fonctionner.")
        
    except Exception as e:
        print(f"\n❌ Erreur: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chart_data())

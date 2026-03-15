"""
API endpoints pour les prédictions de prix BVMT
"""

from fastapi import APIRouter, Query, HTTPException, Depends
from typing import List, Optional, Dict
import logging

from ..services.dataset_service import dataset_service
from ..services.prediction_service import prediction_service
from ..services.visualization_service import visualization_service
from .auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/prediction", tags=["Price Prediction"])

# Cache global des datasets chargés
_dataset_cache = None
_dataset_symbols = None


def get_dataset():
    """Récupère le dataset en cache"""
    global _dataset_cache, _dataset_symbols
    
    if _dataset_cache is None:
        try:
            raw_data = dataset_service.load_all_datasets()
            _dataset_cache = dataset_service.clean_dataset(raw_data)
            _dataset_symbols = dataset_service.get_available_symbols(_dataset_cache)
            logger.info(f"✅ Dataset chargé en cache: {len(_dataset_symbols)} symboles")
        except Exception as e:
            logger.error(f"❌ Erreur chargement dataset: {e}")
            return None
    
    return _dataset_cache


@router.get("/symbols")
async def get_symbols(current_user=Depends(get_current_user)):
    """
    Retourne la liste des symboles disponibles
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        symbols = dataset_service.get_available_symbols(df)
        
        return {
            'symbols': sorted(symbols),
            'total': len(symbols),
            'status': 'success'
        }
    except Exception as e:
        logger.error(f"Erreur symbols: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_status(current_user=Depends(get_current_user)):
    """
    Vérifie le statut du service de prédiction
    """
    try:
        df = get_dataset()
        if df is None:
            return {'status': 'error', 'message': 'Dataset non chargé'}
        
        return {
            'status': 'ready',
            'total_records': len(df),
            'total_symbols': len(dataset_service.get_available_symbols(df)),
            'date_range': {
                'start': str(df['SEANCE'].min()),
                'end': str(df['SEANCE'].max())
            }
        }
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


@router.post("/forecast/{symbol}")
async def forecast_price(
    symbol: str,
    lookback_days: int = Query(365, ge=30, le=2000),
    forecast_days: int = Query(5, ge=1, le=10),
    current_user=Depends(get_current_user)
):
    """
    Prédiction des prix pour les N prochains jours ouvrables
    
    Args:
        symbol: Code du symbole (ex: SFBT, BT, BIAT)
        lookback_days: Jours d'historique pour l'entraînement (30-2000)
        forecast_days: Jours à prédire (1-10, défaut 5)
    
    Returns:
        {
            'symbol': str,
            'current_price': float,
            'predictions': [
                {
                    'date': str,
                    'day': str,
                    'price': float,
                    'change_percent': float,
                    'confidence': float
                }
            ],
            'metrics': {
                'rmse': float,
                'mae': float,
                'mape': float,
                'directional_accuracy': float
            },
            'trend': str,  # HAUSSE, BAISSE, STABLE
            'confidence_level': str  # TRÈS ÉLEVÉE, ÉLEVÉE, MOYENNE, FAIBLE
        }
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        # Extraire la série temporelle
        ts_df = dataset_service.get_symbol_timeseries(df, symbol, lookback_days)
        
        if ts_df.empty or len(ts_df) < 30:
            raise HTTPException(
                status_code=400,
                detail=f"Données insuffisantes pour {symbol}"
            )
        
        # Prédire
        result = prediction_service.forecast_future(ts_df, symbol, forecast_days)
        
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur forecast {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/liquidity/{symbol}")
async def get_liquidity_analysis(
    symbol: str,
    lookback_days: int = Query(365, ge=30, le=2000),
    current_user=Depends(get_current_user)
):
    """
    Analyse de liquidité pour un symbole
    
    Returns:
        {
            'symbol': str,
            'high_liquidity_prob': float,  # 0-1
            'low_liquidity_prob': float,   # 0-1
            'avg_volume': float,
            'std_volume': float,
            'total_volume': float,
            'recommendation': str  # BONNE, ACCEPTABLE, MAUVAISE
        }
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        ts_df = dataset_service.get_symbol_timeseries(df, symbol, lookback_days)
        
        if ts_df.empty:
            raise HTTPException(status_code=400, detail=f"Symbole {symbol} non trouvé")
        
        liquidity = dataset_service.calculate_liquidity_metrics(ts_df)
        
        # Recommandation
        high_prob = liquidity['high_liquidity_prob']
        if high_prob > 0.4:
            recommendation = 'BONNE - Opportunités de trading fréquentes'
        elif high_prob > 0.2:
            recommendation = 'ACCEPTABLE - Trading possible à heures creuses'
        else:
            recommendation = 'MAUVAISE - Liquidité faible, attendre amélioration'
        
        return {
            'symbol': symbol,
            'high_liquidity_prob': liquidity['high_liquidity_prob'],
            'low_liquidity_prob': liquidity['low_liquidity_prob'],
            'avg_volume': liquidity['avg_volume'],
            'std_volume': liquidity['std_volume'],
            'total_volume': liquidity['total_volume'],
            'recommendation': recommendation,
            'analysis_period_days': lookback_days
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur liquidity {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/signals/{symbol}")
async def get_trading_signals(
    symbol: str,
    lookback_days: int = Query(365, ge=30, le=2000),
    current_user=Depends(get_current_user)
):
    """
    Signaux d'entrée/sortie optimaux basés sur les prédictions et liquidité
    
    Returns:
        {
            'symbol': str,
            'recommendation': str,  # BUY, SELL, HOLD
            'best_entry_date': str,
            'best_exit_date': str,
            'target_price': float,
            'rationale': List[str]
        }
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        ts_df = dataset_service.get_symbol_timeseries(df, symbol, lookback_days)
        
        if ts_df.empty:
            raise HTTPException(status_code=400, detail=f"Symbole {symbol} non trouvé")
        
        # Obtenir les prédictions
        forecast_result = prediction_service.forecast_future(ts_df, symbol, 5)
        
        if 'error' in forecast_result:
            raise HTTPException(status_code=400, detail=forecast_result['error'])
        
        # Obtenir les métriques de liquidité
        liquidity = dataset_service.calculate_liquidity_metrics(ts_df)
        
        # Générer les signaux
        signals = prediction_service.generate_entry_exit_signals(
            forecast_result['predictions'],
            liquidity
        )
        
        return {
            'symbol': symbol,
            'recommendation': signals['recommendation'],
            'best_entry_date': signals['best_entry'],
            'best_exit_date': signals['best_exit'],
            'target_price': forecast_result['predictions'][-1]['price'] if forecast_result['predictions'] else None,
            'current_price': forecast_result['current_price'],
            'rationale': signals['rationale'],
            'trend': forecast_result['trend'],
            'confidence': forecast_result['confidence_level']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur signals {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/batch/forecast")
async def batch_forecast(
    symbols: str = Query(..., description="Symboles séparés par virgule ex: SFBT,BT,BIAT"),
    lookback_days: int = Query(365, ge=30, le=2000),
    current_user=Depends(get_current_user)
):
    """
    Prédictions pour plusieurs symboles en une seule requête
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        symbol_list = [s.strip().upper() for s in symbols.split(',')]
        results = []
        
        for symbol in symbol_list:
            try:
                ts_df = dataset_service.get_symbol_timeseries(df, symbol, lookback_days)
                
                if ts_df.empty or len(ts_df) < 30:
                    results.append({'symbol': symbol, 'status': 'insufficient_data'})
                    continue
                
                forecast_result = prediction_service.forecast_future(ts_df, symbol, 5)
                forecast_result['status'] = 'success'
                results.append(forecast_result)
                
            except Exception as e:
                results.append({'symbol': symbol, 'status': 'error', 'error': str(e)})
        
        return {
            'total_requested': len(symbol_list),
            'total_successful': len([r for r in results if r.get('status') == 'success']),
            'forecasts': results
        }
        
    except Exception as e:
        logger.error(f"Erreur batch forecast: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/visualization/{symbol}")
async def get_visualization(
    symbol: str,
    lookback_days: int = Query(365, ge=30, le=2000),
    current_user=Depends(get_current_user)
):
    """
    Obtient les graphiques de prédiction et liquidité
    """
    try:
        df = get_dataset()
        if df is None:
            raise HTTPException(status_code=500, detail="Dataset non disponible")
        
        ts_df = dataset_service.get_symbol_timeseries(df, symbol, lookback_days)
        
        if ts_df.empty:
            raise HTTPException(status_code=400, detail=f"Symbole {symbol} non trouvé")
        
        # Obtenir les prédictions
        forecast_result = prediction_service.forecast_future(ts_df, symbol, 5)
        
        if 'error' in forecast_result:
            raise HTTPException(status_code=400, detail=forecast_result['error'])
        
        # Obtenir les métriques de liquidité
        liquidity = dataset_service.calculate_liquidity_metrics(ts_df)
        
        # Générer les graphiques
        chart_forecast = visualization_service.plot_forecast_vs_historical(
            ts_df, forecast_result['predictions'], symbol, forecast_result['metrics']
        )
        
        chart_liquidity = visualization_service.plot_liquidity_analysis(
            ts_df, symbol, liquidity
        )
        
        chart_future = visualization_service.plot_future_prices_bar(
            forecast_result['predictions'], symbol
        )
        
        return {
            'symbol': symbol,
            'charts': {
                'forecast_vs_historical': chart_forecast,
                'liquidity_analysis': chart_liquidity,
                'future_prices': chart_future
            },
            'forecast': forecast_result,
            'liquidity': liquidity
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur visualisation {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

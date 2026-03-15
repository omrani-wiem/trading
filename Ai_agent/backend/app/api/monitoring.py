"""
Monitoring and Intelligence API Endpoints
Endpoints pour l'analyse des anomalies, comportements suspects et prévisions
"""

from fastapi import APIRouter, Query, HTTPException, Depends
from typing import List, Optional, Dict
from datetime import datetime
import logging

from ..services.anomaly_detection_service import anomaly_service
from ..services.suspicious_behavior_service import suspicious_behavior_service
from ..services.price_forecasting_service import price_forecasting_service
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/monitoring", tags=["Monitoring & Intelligence"])


# =====================================================
# ANOMALY DETECTION ENDPOINTS
# =====================================================

@router.post("/anomalies/detect")
async def detect_anomalies(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    volumes: List[float] = Query(..., description="List of volumes"),
    bid: Optional[float] = Query(None, description="Bid price"),
    ask: Optional[float] = Query(None, description="Ask price"),
    current_user: dict = Depends(get_current_user)
):
    """
    Détecter toutes les anomalies pour un titre
    
    Returns:
        - Anomalies de prix (Z-score, gaps)
        - Anomalies de volume (spikes, outliers)
        - Anomalies de volatilité
        - Patterns suspects
        - Problèmes de microstructure de marché
    """
    try:
        result = anomaly_service.detect_all_anomalies(
            symbol=symbol,
            prices=prices,
            volumes=volumes,
            bid=bid,
            ask=ask,
            last_price=prices[-1] if prices else None
        )
        return result
    except Exception as e:
        logger.error(f"Anomaly detection error for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@router.post("/anomalies/price")
async def detect_price_anomalies(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    lookback: int = Query(20, description="Lookback period"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter les anomalies de prix"""
    try:
        result = anomaly_service.detect_price_anomalies(prices, symbol, lookback)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/anomalies/volume")
async def detect_volume_anomalies(
    symbol: str = Query(..., description="Stock symbol"),
    volumes: List[float] = Query(..., description="List of volumes"),
    lookback: int = Query(20, description="Lookback period"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter les anomalies de volume"""
    try:
        result = anomaly_service.detect_volume_anomalies(volumes, symbol, lookback)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/anomalies/volatility")
async def detect_volatility_anomalies(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    lookback: int = Query(20, description="Lookback period"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter les anomalies de volatilité"""
    try:
        result = anomaly_service.detect_volatility_anomalies(prices, symbol, lookback)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/anomalies/patterns")
async def detect_pattern_anomalies(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    volumes: List[float] = Query(..., description="List of volumes"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter les patterns suspects"""
    try:
        result = anomaly_service.detect_pattern_anomalies(prices, volumes, symbol)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# SUSPICIOUS BEHAVIOR DETECTION ENDPOINTS
# =====================================================

@router.post("/suspicious/detect-all")
async def detect_all_suspicious(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    volumes: List[float] = Query(..., description="List of volumes"),
    market_sentiment: float = Query(0.5, description="Market sentiment (-1 to 1)"),
    current_user: dict = Depends(get_current_user)
):
    """
    Détecter tous les comportements suspects
    
    Returns:
        - Pump and Dump patterns
        - Wash Trading signals
        - Unusual price movements
        - Overall risk level (NONE, MEDIUM, HIGH, CRITICAL)
    """
    try:
        result = suspicious_behavior_service.detect_all_suspicious_behaviors(
            symbol=symbol,
            prices=prices,
            volumes=volumes,
            market_sentiment=market_sentiment
        )
        return result
    except Exception as e:
        logger.error(f"Suspicious behavior detection error for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/suspicious/pump-and-dump")
async def detect_pump_and_dump(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    volumes: List[float] = Query(..., description="List of volumes"),
    time_window_hours: int = Query(24, description="Time window in hours"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter le pattern Pump and Dump"""
    try:
        result = suspicious_behavior_service.detect_pump_and_dump(
            symbol, prices, volumes, time_window_hours
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/suspicious/unusual-movement")
async def detect_unusual_movement(
    symbol: str = Query(..., description="Stock symbol"),
    current_price: float = Query(..., description="Current price"),
    previous_price: float = Query(..., description="Previous price"),
    market_sentiment: float = Query(0.5, description="Market sentiment"),
    current_user: dict = Depends(get_current_user)
):
    """Détecter les mouvements de prix anormaux"""
    try:
        result = suspicious_behavior_service.detect_unusual_price_movement(
            symbol, current_price, previous_price, market_sentiment
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# PRICE FORECASTING ENDPOINTS
# =====================================================

@router.post("/forecast/all-methods")
async def forecast_all_methods(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    periods: int = Query(5, description="Number of periods to forecast"),
    current_user: dict = Depends(get_current_user)
):
    """
    Générer des prévisions de prix avec tous les modèles disponibles
    
    Returns:
        - Prévisions ensemble (combinaison optimale)
        - Prévisions individuelles (ARIMA, Exponential Smoothing, LSTM)
        - Niveau de confiance
        - Qualité du modèle (MAPE, RMSE)
    """
    try:
        result = price_forecasting_service.forecast_all_methods(
            symbol=symbol,
            prices=prices,
            periods=periods
        )
        return result
    except Exception as e:
        logger.error(f"Price forecasting error for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/ensemble")
async def forecast_ensemble(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    periods: int = Query(5, description="Number of periods to forecast"),
    current_user: dict = Depends(get_current_user)
):
    """Générer des prévisions avec modèle ensemble"""
    try:
        result = price_forecasting_service.forecast_ensemble(symbol, prices, periods)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/arima")
async def forecast_arima(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    periods: int = Query(5, description="Number of periods to forecast"),
    current_user: dict = Depends(get_current_user)
):
    """Générer des prévisions avec modèle ARIMA"""
    try:
        result = price_forecasting_service.forecast_arima(symbol, prices, periods)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/lstm")
async def forecast_lstm(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    periods: int = Query(5, description="Number of periods to forecast"),
    current_user: dict = Depends(get_current_user)
):
    """Générer des prévisions avec modèle LSTM (Deep Learning)"""
    try:
        result = price_forecasting_service.forecast_lstm(symbol, prices, periods)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/confidence")
async def get_forecast_confidence(
    symbol: str = Query(..., description="Stock symbol"),
    forecast_method: str = Query("ensemble", description="Forecast method"),
    predictions: List[float] = Query(..., description="List of predictions"),
    current_price: float = Query(..., description="Current price"),
    current_user: dict = Depends(get_current_user)
):
    """Analyser la confiance dans une prévision"""
    try:
        forecast = {
            "method": forecast_method,
            "predictions": predictions,
            "model_quality": {"mape": 15}  # Estimation par défaut
        }
        result = price_forecasting_service.get_price_prediction_confidence(
            symbol, forecast, current_price
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# COMPREHENSIVE INTELLIGENCE ENDPOINTS
# =====================================================

@router.post("/intelligence/market-health")
async def analyze_market_health(
    symbol: str = Query(..., description="Stock symbol"),
    prices: List[float] = Query(..., description="List of prices"),
    volumes: List[float] = Query(..., description="List of volumes"),
    market_sentiment: float = Query(0.5, description="Market sentiment"),
    current_user: dict = Depends(get_current_user)
):
    """
    Analyse complète de la santé du marché pour un titre
    Combine anomalies, comportements suspects et prévisions
    """
    try:
        result = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "analysis": {}
        }
        
        # Anomalies
        anomalies = anomaly_service.detect_all_anomalies(
            symbol, prices, volumes,
            last_price=prices[-1] if prices else None
        )
        result["analysis"]["anomalies"] = {
            "detected": bool(anomalies.get("anomalies")),
            "level": anomalies.get("overall_anomaly_level", "NONE"),
            "count": len(anomalies.get("anomalies", []))
        }
        
        # Comportements suspects
        suspicious = suspicious_behavior_service.detect_all_suspicious_behaviors(
            symbol, prices, volumes, market_sentiment=market_sentiment
        )
        result["analysis"]["suspicious_behaviors"] = {
            "detected": bool(suspicious.get("suspicious_behaviors")),
            "level": suspicious.get("overall_risk_level", "NONE"),
            "count": suspicious.get("alert_count", 0)
        }
        
        # Prévisions
        forecast = price_forecasting_service.forecast_ensemble(symbol, prices, 5)
        result["analysis"]["forecast"] = {
            "method": "ensemble",
            "predictions": forecast.get("predictions", []),
            "success": forecast.get("success", False)
        }
        
        # Health Score
        health_score = 100
        health_score -= len(anomalies.get("anomalies", [])) * 10
        health_score -= suspicious.get("alert_count", 0) * 15
        health_score = max(0, health_score)
        
        result["analysis"]["health_score"] = health_score
        result["analysis"]["overall_status"] = (
            "CRITICAL" if health_score < 30 else
            "WARNING" if health_score < 60 else
            "HEALTHY"
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Market health analysis error for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/intelligence/status")
async def get_monitoring_status(current_user: dict = Depends(get_current_user)):
    """Obtenir le statut du système de monitoring"""
    try:
        return {
            "status": "operational",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "anomaly_detection": "active",
                "suspicious_behavior_detection": "active",
                "price_forecasting": "active"
            },
            "capabilities": {
                "price_anomalies": True,
                "volume_anomalies": True,
                "volatility_anomalies": True,
                "pattern_detection": True,
                "market_microstructure": True,
                "pump_and_dump_detection": True,
                "unusual_movements": True,
                "arima_forecasting": True,
                "exponential_smoothing": True,
                "lstm_forecasting": True,
                "ensemble_forecasting": True
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

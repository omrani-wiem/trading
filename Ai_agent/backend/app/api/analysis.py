from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional

from ..models.schemas import BacktestCreate, BacktestResult
from ..services.backtest_service import BacktestService
from ..services.market_service import MarketDataService
from ..services.technical_analysis_service import TechnicalAnalysisService, PatternRecognitionService
from ..services.risk_management_service import RiskManagementService, PerformanceAnalysisService
from ..services.alert_service import AlertService, WatchlistService
from .auth import get_current_user, get_db
from ..models.models import User
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import pandas as pd

router = APIRouter(prefix="/analysis", tags=["Analysis & Backtest"])


@router.post("/backtest", response_model=BacktestResult)
async def run_backtest(
    backtest_data: BacktestCreate,
    current_user = Depends(get_current_user)
):
    """Exécute un backtest de stratégie"""
    try:
        result = await BacktestService.run_backtest(backtest_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Backtest failed: {str(e)}")


@router.get("/indicators/{symbol}")
async def get_technical_indicators(
    symbol: str,
    interval: str = "1d",
    period: str = "6mo",
    current_user = Depends(get_current_user)
):
    """Calcule les indicateurs techniques pour un symbole"""
    try:
        # Récupérer les données
        data = await MarketDataService.get_historical_data(symbol, interval, period)
        
        # Convertir en DataFrame
        df = pd.DataFrame([{
            'timestamp': c.timestamp,
            'open': c.open,
            'high': c.high,
            'low': c.low,
            'close': c.close,
            'volume': c.volume
        } for c in data.candles])
        
        df.set_index('timestamp', inplace=True)
        
        # Calculer les indicateurs
        df_with_indicators = TechnicalAnalysisService.calculate_indicators_from_df(df)
        
        # Convertir en dict pour la réponse
        latest = df_with_indicators.iloc[-1].to_dict()
        
        # Gérer les noms de colonnes (majuscules ou minuscules)
        close_col = 'Close' if 'Close' in latest else 'close'
        
        return {
            "symbol": symbol,
            "timestamp": df_with_indicators.index[-1].isoformat(),
            "price": latest.get(close_col),
            "indicators": {
                "RSI": latest.get('RSI'),
                "MACD": latest.get('MACD'),
                "MACD_signal": latest.get('MACD_signal'),
                "BB_upper": latest.get('BB_upper'),
                "BB_middle": latest.get('BB_middle'),
                "BB_lower": latest.get('BB_lower'),
                "SMA_20": latest.get('SMA_20'),
                "SMA_50": latest.get('SMA_50'),
                "SMA_200": latest.get('SMA_200'),
                "EMA_12": latest.get('EMA_12'),
                "EMA_26": latest.get('EMA_26'),
                "ATR": latest.get('ATR'),
                "Volume_SMA": latest.get('Volume_SMA')
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/signals/{symbol}")
async def get_trading_signals(
    symbol: str,
    interval: str = "1d",
    period: str = "6mo",
    current_user = Depends(get_current_user)
):
    """Génère des signaux de trading pour un symbole"""
    try:
        # Récupérer les données
        data = await MarketDataService.get_historical_data(symbol, interval, period)
        
        # Convertir en DataFrame
        df = pd.DataFrame([{
            'timestamp': c.timestamp,
            'open': c.open,
            'high': c.high,
            'low': c.low,
            'close': c.close,
            'volume': c.volume
        } for c in data.candles])
        
        df.set_index('timestamp', inplace=True)
        
        # Calculer les indicateurs
        df_with_indicators = TechnicalAnalysisService.calculate_indicators(df)
        
        # Générer les signaux
        signals = TechnicalAnalysisService.generate_signals(df_with_indicators)
        
        return {
            "symbol": symbol,
            "timestamp": df_with_indicators.index[-1].isoformat(),
            "signals": signals
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/chart-data/{symbol}")
async def get_chart_data(
    symbol: str,
    interval: str = "1d",
    period: str = "6mo",
    current_user = Depends(get_current_user)
):
    """Récupère les données pour les graphiques avec indicateurs"""
    try:
        # Récupérer les données
        data = await MarketDataService.get_historical_data(symbol, interval, period)
        
        # Convertir en DataFrame
        df = pd.DataFrame([{
            'timestamp': c.timestamp,
            'open': c.open,
            'high': c.high,
            'low': c.low,
            'close': c.close,
            'volume': c.volume
        } for c in data.candles])
        
        df.set_index('timestamp', inplace=True)
        
        # Calculer les indicateurs
        df_with_indicators = TechnicalAnalysisService.calculate_indicators_from_df(df)
        
        # Préparer les données pour le graphique
        chart_data = []
        for idx, row in df_with_indicators.iterrows():
            # Gérer les noms de colonnes (majuscules ou minuscules)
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
                "MACD": float(row['MACD']) if pd.notna(row['MACD']) else None,
                "MACD_signal": float(row['MACD_signal']) if pd.notna(row['MACD_signal']) else None,
                "BB_upper": float(row['BB_upper']) if pd.notna(row['BB_upper']) else None,
                "BB_middle": float(row['BB_middle']) if pd.notna(row['BB_middle']) else None,
                "BB_lower": float(row['BB_lower']) if pd.notna(row['BB_lower']) else None,
                "SMA_20": float(row['SMA_20']) if pd.notna(row['SMA_20']) else None,
                "SMA_50": float(row['SMA_50']) if pd.notna(row['SMA_50']) else None,
                "SMA_200": float(row['SMA_200']) if pd.notna(row['SMA_200']) else None
            })
        
        return {
            "symbol": symbol,
            "interval": interval,
            "data": chart_data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============ NOUVEAUX ENDPOINTS D'ANALYSE AVANCÉE ============

@router.get("/signals/{symbol}")
async def get_trading_signals(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    """Génère des signaux d'achat/vente basés sur l'analyse technique"""
    try:
        signals = await TechnicalAnalysisService.generate_signals(symbol)
        return signals
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/support-resistance/{symbol}")
async def get_support_resistance_levels(
    symbol: str,
    period: str = Query("6mo", description="Period for analysis"),
    current_user: User = Depends(get_current_user)
):
    """Identifie les niveaux de support et résistance"""
    try:
        levels = await TechnicalAnalysisService.get_support_resistance(symbol, period)
        return levels
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patterns/{symbol}")
async def detect_chart_patterns(
    symbol: str,
    period: str = Query("3mo", description="Period for pattern detection"),
    current_user: User = Depends(get_current_user)
):
    """Détecte les patterns de chandelier classiques"""
    try:
        patterns = await PatternRecognitionService.detect_patterns(symbol, period)
        return patterns
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/risk-reward")
async def calculate_risk_reward_ratio(
    entry_price: float,
    stop_loss: float,
    take_profit: float,
    current_user: User = Depends(get_current_user)
):
    """Calcule le ratio risque/récompense"""
    try:
        ratio = await TechnicalAnalysisService.calculate_risk_reward(
            entry_price, stop_loss, take_profit
        )
        return ratio
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/position-size")
async def calculate_optimal_position_size(
    account_balance: float,
    risk_percentage: float,
    entry_price: float,
    stop_loss: float,
    current_user: User = Depends(get_current_user)
):
    """Calcule la taille de position optimale"""
    try:
        position_size = await TechnicalAnalysisService.calculate_position_size(
            account_balance, risk_percentage, entry_price, stop_loss
        )
        return position_size
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============ GESTION DES RISQUES ============

@router.get("/risk/portfolio")
async def get_portfolio_risk_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyse complète du risque du portefeuille"""
    try:
        risk_analysis = RiskManagementService.calculate_portfolio_risk(db, current_user)
        return risk_analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/risk/var")
async def calculate_value_at_risk(
    portfolio_value: float,
    daily_volatility: float,
    confidence_level: float = Query(0.95, ge=0.90, le=0.99),
    time_horizon: int = Query(1, ge=1, le=30),
    current_user: User = Depends(get_current_user)
):
    """Calcule la Value at Risk (VaR) du portefeuille"""
    try:
        var = RiskManagementService.calculate_var(
            portfolio_value, daily_volatility, confidence_level, time_horizon
        )
        return var
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/risk/stop-loss-suggestion")
async def get_stop_loss_suggestion(
    entry_price: float,
    risk_tolerance: str = Query("MEDIUM", regex="^(CONSERVATIVE|MEDIUM|AGGRESSIVE)$"),
    atr: Optional[float] = None,
    current_user: User = Depends(get_current_user)
):
    """Suggère un niveau de stop loss basé sur le profil de risque"""
    try:
        suggestion = RiskManagementService.suggest_stop_loss(
            entry_price, risk_tolerance, atr
        )
        return suggestion
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/risk/take-profit-suggestion")
async def get_take_profit_suggestion(
    entry_price: float,
    stop_loss: float,
    risk_reward_ratio: float = Query(2.0, ge=1.0, le=10.0),
    current_user: User = Depends(get_current_user)
):
    """Suggère un niveau de take profit basé sur le ratio R:R"""
    try:
        suggestion = RiskManagementService.suggest_take_profit(
            entry_price, stop_loss, risk_reward_ratio
        )
        return suggestion
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============ PERFORMANCE & STATISTIQUES ============

@router.get("/performance/stats")
async def get_trading_statistics(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Statistiques de trading sur une période"""
    try:
        stats = PerformanceAnalysisService.calculate_trading_stats(db, current_user, days)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/equity-curve")
async def get_equity_curve(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Courbe d'équité du compte"""
    try:
        equity_curve = PerformanceAnalysisService.get_equity_curve(db, current_user, days)
        return equity_curve
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ ALERTES DE PRIX ============

@router.post("/alerts")
async def create_price_alert(
    symbol: str,
    condition: str,
    target_price: float,
    message: Optional[str] = None,
    expires_in_days: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crée une alerte de prix"""
    try:
        expires_at = None
        if expires_in_days:
            expires_at = datetime.now() + timedelta(days=expires_in_days)
        
        alert = AlertService.create_alert(
            db, current_user, symbol, condition, target_price, message, expires_at
        )
        
        return {
            "id": alert.id,
            "symbol": alert.symbol,
            "condition": alert.condition,
            "target_price": alert.target_price,
            "message": alert.message,
            "is_active": alert.is_active,
            "created_at": alert.created_at.isoformat(),
            "expires_at": alert.expires_at.isoformat() if alert.expires_at else None
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/alerts")
async def get_user_alerts(
    active_only: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Liste des alertes de l'utilisateur"""
    try:
        alerts = AlertService.get_user_alerts(db, current_user, active_only)
        
        return {
            "alerts": [
                {
                    "id": alert.id,
                    "symbol": alert.symbol,
                    "condition": alert.condition,
                    "target_price": alert.target_price,
                    "current_price": alert.current_price,
                    "message": alert.message,
                    "is_active": alert.is_active,
                    "triggered": alert.triggered,
                    "triggered_at": alert.triggered_at.isoformat() if alert.triggered_at else None,
                    "created_at": alert.created_at.isoformat()
                }
                for alert in alerts
            ],
            "count": len(alerts)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/alerts/{alert_id}")
async def delete_price_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Supprime une alerte"""
    try:
        AlertService.delete_alert(db, alert_id, current_user)
        return {"message": "Alert deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/watchlist/quotes")
async def get_watchlist_with_quotes(
    symbols: str = Query(..., description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère les cours de tous les symboles de la watchlist"""
    try:
        symbol_list = [s.strip().upper() for s in symbols.split(",")]
        quotes = await WatchlistService.get_watchlist_quotes(db, current_user, symbol_list)
        
        return {
            "watchlist": quotes,
            "count": len(quotes)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

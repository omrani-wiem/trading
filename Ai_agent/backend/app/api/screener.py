"""
Endpoints API pour le screener d'actions
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import List, Optional, Dict
from ..services.screener_service import StockScreenerService, PresetScreeners
from .auth import get_current_user
from ..models.models import User

router = APIRouter(prefix="/screener", tags=["Stock Screener"])


@router.post("/technical")
async def screen_by_technical_criteria(
    criteria: Dict = Body(..., example={
        "rsi_oversold": True,
        "price_above_sma": True,
        "sma_period": 20,
        "macd_bullish": True,
        "min_price": 10,
        "max_price": 500
    }),
    universe: Optional[List[str]] = Body(None),
    current_user: User = Depends(get_current_user)
):
    """
    Filtre les actions selon des critères techniques personnalisés
    
    Critères disponibles:
    - rsi_oversold: bool (RSI < 30)
    - rsi_overbought: bool (RSI > 70)
    - price_above_sma: bool + sma_period: int
    - price_below_sma: bool + sma_period: int
    - macd_bullish: bool
    - macd_bearish: bool
    - volume_surge: bool (volume > 1.5x moyenne)
    - min_price: float
    - max_price: float
    """
    try:
        results = await StockScreenerService.screen_by_technical(criteria, universe)
        return {
            "criteria": criteria,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/momentum")
async def screen_by_momentum(
    min_change_percent: float = Query(5.0, description="Minimum change percentage"),
    period_days: int = Query(30, ge=1, le=365),
    universe: Optional[str] = Query(None, description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user)
):
    """Trouve les actions avec le plus fort momentum"""
    try:
        universe_list = [s.strip().upper() for s in universe.split(",")] if universe else None
        results = await StockScreenerService.screen_momentum(
            min_change_percent, period_days, universe_list
        )
        return {
            "min_change_percent": min_change_percent,
            "period_days": period_days,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/breakouts")
async def screen_for_breakouts(
    period: str = Query("3mo", description="Period for analysis"),
    universe: Optional[str] = Query(None, description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user)
):
    """Détecte les breakouts (cassures de résistance)"""
    try:
        universe_list = [s.strip().upper() for s in universe.split(",")] if universe else None
        results = await StockScreenerService.screen_breakouts(period, universe_list)
        return {
            "period": period,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/value")
async def screen_for_value_stocks(
    max_pe_ratio: float = Query(15.0, description="Maximum P/E ratio"),
    min_dividend_yield: float = Query(2.0, description="Minimum dividend yield (%)"),
    universe: Optional[str] = Query(None, description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user)
):
    """Screener pour actions value (sous-évaluées)"""
    try:
        universe_list = [s.strip().upper() for s in universe.split(",")] if universe else None
        results = await StockScreenerService.screen_value(
            max_pe_ratio, min_dividend_yield, universe_list
        )
        return {
            "max_pe_ratio": max_pe_ratio,
            "min_dividend_yield": min_dividend_yield,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-movers")
async def get_top_gainers_and_losers(
    period: str = Query("1d", description="1d, 1wk, 1mo"),
    limit: int = Query(10, ge=1, le=50),
    universe: Optional[str] = Query(None, description="Comma-separated symbols"),
    current_user: User = Depends(get_current_user)
):
    """Top des hausses et baisses du jour/semaine/mois"""
    try:
        universe_list = [s.strip().upper() for s in universe.split(",")] if universe else None
        results = await StockScreenerService.top_gainers_losers(period, limit, universe_list)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ SCREENERS PRÉDÉFINIS ============

@router.get("/presets/swing-trading")
async def swing_trading_screener(
    current_user: User = Depends(get_current_user)
):
    """
    Screener prédéfini pour swing trading (2-10 jours)
    Critères: Prix > SMA20, MACD bullish, Volume élevé
    """
    try:
        results = await PresetScreeners.swing_trading_setup()
        return {
            "strategy": "Swing Trading",
            "description": "Actions avec setup pour swing trading (2-10 jours)",
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/presets/day-trading")
async def day_trading_screener(
    current_user: User = Depends(get_current_user)
):
    """
    Screener prédéfini pour day trading
    Critères: Fort momentum intraday, volume élevé
    """
    try:
        results = await PresetScreeners.day_trading_setup()
        return {
            "strategy": "Day Trading",
            "description": "Actions volatiles pour day trading",
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/presets/value-investing")
async def value_investing_screener(
    current_user: User = Depends(get_current_user)
):
    """
    Screener prédéfini pour investissement value
    Critères: P/E bas, dividendes élevés, sous-évaluées
    """
    try:
        results = await PresetScreeners.long_term_value()
        return {
            "strategy": "Value Investing",
            "description": "Actions sous-évaluées pour long terme",
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/presets/breakout-trading")
async def breakout_trading_screener(
    current_user: User = Depends(get_current_user)
):
    """
    Screener prédéfini pour trading de breakouts
    Critères: Prix proche ou cassant résistance clé
    """
    try:
        results = await PresetScreeners.breakout_trading()
        return {
            "strategy": "Breakout Trading",
            "description": "Actions en breakout ou prêtes à casser résistance",
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/universe")
async def get_default_universe(
    current_user: User = Depends(get_current_user)
):
    """Retourne l'univers d'actions par défaut pour le screener"""
    return {
        "universe": StockScreenerService.DEFAULT_UNIVERSE,
        "count": len(StockScreenerService.DEFAULT_UNIVERSE),
        "categories": {
            "us_tech": ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "NFLX"],
            "us_finance": ["JPM", "BAC", "GS", "MS", "WFC"],
            "etfs": ["SPY", "QQQ", "IWM", "DIA"],
            "tunisian": ["BIAT.TN", "STB.TN", "TT.TN", "ORANGE.TN", "POULINA.TN"]
        }
    }

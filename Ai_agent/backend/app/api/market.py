from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from ..models.schemas import MarketQuote, MarketDataResponse, EconomicEvent, NewsArticle
from ..services.market_service import MarketDataService, EconomicCalendarService, NewsService, TunisianMarketService
from .auth import get_current_user

router = APIRouter(prefix="/market", tags=["Market Data"])


@router.get("/quote/{symbol}", response_model=MarketQuote)
async def get_quote(symbol: str, current_user = Depends(get_current_user)):
    """Récupère le cours actuel d'un symbole"""
    try:
        quote = await MarketDataService.get_quote(symbol)
        return quote
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Symbol not found: {str(e)}")


@router.get("/quotes", response_model=List[MarketQuote])
async def get_multiple_quotes(
    symbols: str = Query(..., description="Comma-separated symbols"),
    current_user = Depends(get_current_user)
):
    """Récupère les cours de plusieurs symboles"""
    symbol_list = [s.strip() for s in symbols.split(",")]
    quotes = await MarketDataService.get_multiple_quotes(symbol_list)
    return quotes


@router.get("/historical/{symbol}", response_model=MarketDataResponse)
async def get_historical_data(
    symbol: str,
    interval: str = Query("1d", description="1m, 5m, 15m, 1h, 1d, 1wk, 1mo"),
    period: str = Query("1mo", description="1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max"),
    current_user = Depends(get_current_user)
):
    """Récupère les données historiques avec chandelier"""
    try:
        data = await MarketDataService.get_historical_data(symbol, interval, period)
        return data
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/search")
async def search_symbols(
    query: str,
    current_user = Depends(get_current_user)
):
    """Recherche de symboles de trading"""
    results = await MarketDataService.search_symbols(query)
    return {"results": results}


@router.get("/calendar", response_model=List[EconomicEvent])
async def get_economic_calendar(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user = Depends(get_current_user)
):
    """Récupère le calendrier économique"""
    if not start_date:
        start_date = datetime.now()
    if not end_date:
        from datetime import timedelta
        end_date = start_date + timedelta(days=7)
    
    events = await EconomicCalendarService.get_events(start_date, end_date)
    
    return [EconomicEvent(**event) for event in events]


@router.get("/news", response_model=List[NewsArticle])
async def get_news(
    symbol: Optional[str] = None,
    limit: int = Query(10, le=50),
    current_user = Depends(get_current_user)
):
    """Récupère les actualités financières"""
    articles = await NewsService.get_news(symbol, limit)
    
    return [NewsArticle(**article) for article in articles]


@router.get("/watchlist")
async def get_watchlist(current_user = Depends(get_current_user)):
    """Récupère la liste de surveillance de l'utilisateur"""
    # À implémenter avec la base de données
    return {
        "watchlist": ["AAPL", "GOOGL", "MSFT", "TSLA", "BTC-USD"]
    }


@router.post("/watchlist")
async def add_to_watchlist(
    symbol: str,
    current_user = Depends(get_current_user)
):
    """Ajoute un symbole à la liste de surveillance"""
    # À implémenter avec la base de données
    return {"message": f"{symbol} added to watchlist"}


@router.delete("/watchlist/{symbol}")
async def remove_from_watchlist(
    symbol: str,
    current_user = Depends(get_current_user)
):
    """Retire un symbole de la liste de surveillance"""
    # À implémenter avec la base de données
    return {"message": f"{symbol} removed from watchlist"}


# ============ NOUVEAUX ENDPOINTS POUR LE MARCHÉ TUNISIEN ============

@router.get("/tunisian/stocks")
async def get_tunisian_stocks(current_user = Depends(get_current_user)):
    """Récupère la liste de toutes les actions tunisiennes disponibles"""
    stocks = TunisianMarketService.get_all_tunisian_stocks()
    return {"stocks": stocks, "count": len(stocks)}


@router.get("/tunisian/quote/{symbol}", response_model=MarketQuote)
async def get_tunisian_quote(symbol: str, current_user = Depends(get_current_user)):
    """Récupère le cours d'une action tunisienne (BVMT)"""
    try:
        quote = await TunisianMarketService.get_tunisian_quote(symbol)
        return quote
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Action tunisienne non trouvée: {str(e)}")


@router.get("/tunisian/index")
async def get_tunindex(current_user = Depends(get_current_user)):
    """Récupère l'indice TUNINDEX de la BVMT"""
    index_data = await TunisianMarketService.get_bvmt_index()
    return index_data


@router.get("/forex/tnd")
async def get_tnd_rates(current_user = Depends(get_current_user)):
    """Récupère les taux de change du Dinar Tunisien (TND)"""
    try:
        rates = await TunisianMarketService.get_tnd_forex_rates()
        return {
            "base_currency": "TND",
            "rates": rates,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur taux de change: {str(e)}")


@router.get("/forex/{from_currency}/{to_currency}")
async def get_forex_rate(
    from_currency: str,
    to_currency: str,
    current_user = Depends(get_current_user)
):
    """Récupère le taux de change entre deux devises (supporte TND)"""
    try:
        rate_data = await MarketDataService.get_forex_rate(from_currency.upper(), to_currency.upper())
        return rate_data
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Taux de change non disponible: {str(e)}")


@router.get("/sentiment/{symbol}")
async def get_market_sentiment(
    symbol: str,
    current_user = Depends(get_current_user)
):
    """Récupère le sentiment de marché pour un symbole (via Finnhub)"""
    try:
        sentiment = await NewsService.get_market_sentiment(symbol)
        return sentiment
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sentiment non disponible: {str(e)}")


@router.get("/quote/{symbol}/multi-api")
async def get_quote_multi_api(
    symbol: str,
    api: str = Query("yfinance", description="yfinance, alpha_vantage, finnhub, twelve_data"),
    current_user = Depends(get_current_user)
):
    """Récupère le cours via une API spécifique avec fallback automatique"""
    try:
        quote = await MarketDataService.get_quote(symbol, preferred_api=api)
        return quote
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Symbol not found: {str(e)}")

import httpx
import yfinance as yf
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from ..models.schemas import MarketQuote, Candle, MarketDataResponse
from ..config.settings import settings
import logging
import asyncio

logger = logging.getLogger(__name__)


class MarketDataService:
    """Service de données de marché en temps réel avec support multi-API"""
    
    @staticmethod
    async def get_quote_alpha_vantage(symbol: str) -> MarketQuote:
        """Récupère le cours via Alpha Vantage API"""
        try:
            if not settings.ALPHA_VANTAGE_API_KEY:
                raise ValueError("Alpha Vantage API key not configured")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://www.alphavantage.co/query"
                params = {
                    "function": "GLOBAL_QUOTE",
                    "symbol": symbol,
                    "apikey": settings.ALPHA_VANTAGE_API_KEY
                }
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if "Global Quote" not in data or not data["Global Quote"]:
                    raise ValueError(f"No data found for symbol {symbol}")
                
                quote_data = data["Global Quote"]
                current_price = float(quote_data.get("05. price", 0))
                previous_close = float(quote_data.get("08. previous close", current_price))
                change = float(quote_data.get("09. change", 0))
                change_percent = float(quote_data.get("10. change percent", "0").replace("%", ""))
                volume = float(quote_data.get("06. volume", 0))
                
                return MarketQuote(
                    symbol=symbol,
                    price=current_price,
                    change=change,
                    change_percent=change_percent,
                    volume=volume,
                    timestamp=datetime.now()
                )
        except Exception as e:
            logger.error(f"Alpha Vantage error for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_quote_finnhub(symbol: str) -> MarketQuote:
        """Récupère le cours via Finnhub API"""
        try:
            if not settings.FINNHUB_API_KEY:
                raise ValueError("Finnhub API key not configured")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Cours actuel
                url = f"https://finnhub.io/api/v1/quote"
                params = {
                    "symbol": symbol,
                    "token": settings.FINNHUB_API_KEY
                }
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if not data or data.get("c") == 0:
                    raise ValueError(f"No data found for symbol {symbol}")
                
                current_price = float(data.get("c", 0))  # Current price
                previous_close = float(data.get("pc", current_price))  # Previous close
                change = current_price - previous_close
                change_percent = (change / previous_close * 100) if previous_close else 0
                
                return MarketQuote(
                    symbol=symbol,
                    price=current_price,
                    change=change,
                    change_percent=change_percent,
                    volume=0,  # Volume non disponible dans cette endpoint
                    timestamp=datetime.now()
                )
        except Exception as e:
            logger.error(f"Finnhub error for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_quote_twelve_data(symbol: str) -> MarketQuote:
        """Récupère le cours via Twelve Data API"""
        try:
            twelve_api_key = getattr(settings, 'TWELVE_DATA_API_KEY', '')
            if not twelve_api_key:
                raise ValueError("Twelve Data API key not configured")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://api.twelvedata.com/quote"
                params = {
                    "symbol": symbol,
                    "apikey": twelve_api_key
                }
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if "code" in data and data["code"] != 200:
                    raise ValueError(f"No data found for symbol {symbol}")
                
                current_price = float(data.get("close", 0))
                previous_close = float(data.get("previous_close", current_price))
                change = float(data.get("change", 0))
                change_percent = float(data.get("percent_change", 0))
                volume = float(data.get("volume", 0))
                
                return MarketQuote(
                    symbol=symbol,
                    price=current_price,
                    change=change,
                    change_percent=change_percent,
                    volume=volume,
                    timestamp=datetime.now()
                )
        except Exception as e:
            logger.error(f"Twelve Data error for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_forex_rate(from_currency: str, to_currency: str) -> Dict:
        """Récupère le taux de change Forex (supporte TND)"""
        try:
            if not settings.ALPHA_VANTAGE_API_KEY:
                raise ValueError("Alpha Vantage API key required for forex")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://www.alphavantage.co/query"
                params = {
                    "function": "CURRENCY_EXCHANGE_RATE",
                    "from_currency": from_currency,
                    "to_currency": to_currency,
                    "apikey": settings.ALPHA_VANTAGE_API_KEY
                }
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                if "Realtime Currency Exchange Rate" not in data:
                    raise ValueError(f"No forex data for {from_currency}/{to_currency}")
                
                rate_data = data["Realtime Currency Exchange Rate"]
                exchange_rate = float(rate_data.get("5. Exchange Rate", 0))
                
                return {
                    "from_currency": from_currency,
                    "to_currency": to_currency,
                    "exchange_rate": exchange_rate,
                    "timestamp": datetime.now(),
                    "bid_price": float(rate_data.get("8. Bid Price", exchange_rate)),
                    "ask_price": float(rate_data.get("9. Ask Price", exchange_rate))
                }
        except Exception as e:
            logger.error(f"Forex error for {from_currency}/{to_currency}: {e}")
            raise
    
    @staticmethod
    async def get_quote(symbol: str, preferred_api: str = "yfinance") -> MarketQuote:
        """Récupère le cours actuel d'un symbole avec fallback multi-API"""
        # Ordre de fallback selon l'API préférée
        api_order = {
            "yfinance": ["yfinance", "alpha_vantage", "finnhub", "twelve_data"],
            "alpha_vantage": ["alpha_vantage", "yfinance", "finnhub", "twelve_data"],
            "finnhub": ["finnhub", "yfinance", "alpha_vantage", "twelve_data"],
            "twelve_data": ["twelve_data", "yfinance", "alpha_vantage", "finnhub"]
        }
        
        apis_to_try = api_order.get(preferred_api, api_order["yfinance"])
        
        for api in apis_to_try:
            try:
                if api == "yfinance":
                    return await MarketDataService._get_quote_yfinance(symbol)
                elif api == "alpha_vantage" and settings.ALPHA_VANTAGE_API_KEY:
                    return await MarketDataService.get_quote_alpha_vantage(symbol)
                elif api == "finnhub" and settings.FINNHUB_API_KEY:
                    return await MarketDataService.get_quote_finnhub(symbol)
                elif api == "twelve_data" and hasattr(settings, 'TWELVE_DATA_API_KEY'):
                    return await MarketDataService.get_quote_twelve_data(symbol)
            except Exception as e:
                logger.warning(f"Failed to get quote from {api} for {symbol}: {e}")
                continue
        
        raise ValueError(f"Failed to fetch quote for {symbol} from all available APIs")
    
    @staticmethod
    async def _get_quote_yfinance(symbol: str) -> MarketQuote:
        """Récupère le cours via Yahoo Finance (méthode originale)"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            history = ticker.history(period="1d")
            
            if history.empty:
                raise ValueError(f"No data found for symbol {symbol}")
            
            current_price = history['Close'].iloc[-1]
            previous_close = info.get('previousClose', current_price)
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
            
            return MarketQuote(
                symbol=symbol,
                price=float(current_price),
                change=float(change),
                change_percent=float(change_percent),
                volume=float(history['Volume'].iloc[-1]),
                timestamp=datetime.now()
            )
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_historical_data(
        symbol: str,
        interval: str = "1d",
        period: str = "1mo"
    ) -> MarketDataResponse:
        """Récupère les données historiques"""
        try:
            ticker = yf.Ticker(symbol)
            history = ticker.history(period=period, interval=interval)
            
            candles = []
            for index, row in history.iterrows():
                candles.append(Candle(
                    timestamp=index.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=float(row['Volume'])
                ))
            
            return MarketDataResponse(
                symbol=symbol,
                candles=candles,
                interval=interval
            )
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_multiple_quotes(symbols: List[str]) -> List[MarketQuote]:
        """Récupère les cours de plusieurs symboles"""
        quotes = []
        for symbol in symbols:
            try:
                quote = await MarketDataService.get_quote(symbol)
                quotes.append(quote)
            except Exception as e:
                logger.warning(f"Failed to fetch {symbol}: {e}")
        return quotes
    
    @staticmethod
    async def search_symbols(query: str) -> List[Dict]:
        """Recherche de symboles"""
        try:
            # Utiliser yfinance pour rechercher
            ticker = yf.Ticker(query)
            info = ticker.info
            
            return [{
                "symbol": query.upper(),
                "name": info.get("longName", query),
                "type": info.get("quoteType", "Unknown"),
                "exchange": info.get("exchange", "Unknown")
            }]
        except Exception as e:
            logger.warning(f"Symbol search failed for {query}: {e}")
            return []


class EconomicCalendarService:
    """Service de calendrier économique avec support Finnhub"""
    
    @staticmethod
    async def get_events(start_date: datetime, end_date: datetime) -> List[Dict]:
        """Récupère les événements économiques via Finnhub"""
        try:
            if settings.FINNHUB_API_KEY:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    url = f"https://finnhub.io/api/v1/calendar/economic"
                    params = {
                        "token": settings.FINNHUB_API_KEY
                    }
                    response = await client.get(url, params=params)
                    response.raise_for_status()
                    data = response.json()
                    
                    events = []
                    for event in data.get("economicCalendar", [])[:20]:
                        events.append({
                            "id": str(event.get("event", "")),
                            "date": datetime.fromisoformat(event.get("time", "").replace("Z", "+00:00")),
                            "country": event.get("country", ""),
                            "event": event.get("event", ""),
                            "impact": event.get("impact", ""),
                            "forecast": str(event.get("estimate", "")),
                            "previous": str(event.get("prev", "")),
                            "actual": str(event.get("actual", "")) if event.get("actual") else None
                        })
                    
                    return events
        except Exception as e:
            logger.warning(f"Failed to fetch economic calendar from Finnhub: {e}")
        
        # Fallback: événements simulés
        events = [
            {
                "id": "1",
                "date": datetime.now(),
                "country": "US",
                "event": "Non-Farm Payrolls",
                "impact": "high",
                "forecast": "200K",
                "previous": "180K",
                "actual": None
            },
            {
                "id": "2",
                "date": datetime.now() + timedelta(days=1),
                "country": "EU",
                "event": "ECB Interest Rate Decision",
                "impact": "high",
                "forecast": "4.50%",
                "previous": "4.50%",
                "actual": None
            },
            {
                "id": "3",
                "date": datetime.now() + timedelta(days=2),
                "country": "UK",
                "event": "GDP Growth Rate",
                "impact": "medium",
                "forecast": "0.5%",
                "previous": "0.3%",
                "actual": None
            },
            {
                "id": "4",
                "date": datetime.now() + timedelta(days=3),
                "country": "TN",
                "event": "Tunisie - Taux Directeur BCT",
                "impact": "high",
                "forecast": "8.00%",
                "previous": "8.00%",
                "actual": None
            },
            {
                "id": "5",
                "date": datetime.now() + timedelta(days=5),
                "country": "TN",
                "event": "Tunisie - Indice des Prix à la Consommation",
                "impact": "medium",
                "forecast": "9.5%",
                "previous": "9.3%",
                "actual": None
            }
        ]
        return events


class TunisianMarketService:
    """Service spécifique pour le marché tunisien (BVMT)"""
    
    # Principales actions tunisiennes (symboles simulés)
    TUNISIAN_STOCKS = {
        "BIAT.TN": {"name": "Banque Internationale Arabe de Tunisie", "sector": "Banking", "base_price": 95.5},
        "STB.TN": {"name": "Société Tunisienne de Banque", "sector": "Banking", "base_price": 8.2},
        "BNA.TN": {"name": "Banque Nationale Agricole", "sector": "Banking", "base_price": 6.5},
        "ATB.TN": {"name": "Arab Tunisian Bank", "sector": "Banking", "base_price": 4.8},
        "ATTIJARI.TN": {"name": "Attijari Bank", "sector": "Banking", "base_price": 25.3},
        "TT.TN": {"name": "Tunisie Télécom", "sector": "Telecom", "base_price": 11.2},
        "ORANGE.TN": {"name": "Orange Tunisie", "sector": "Telecom", "base_price": 14.5},
        "POULINA.TN": {"name": "Poulina Group Holding", "sector": "Conglomerate", "base_price": 28.7},
        "SIPHAT.TN": {"name": "SIPHAT", "sector": "Pharmaceuticals", "base_price": 45.2},
        "SFBT.TN": {"name": "Société Franco-Belge de Tubes", "sector": "Industry", "base_price": 3.8},
        "TUNISAIR.TN": {"name": "Tunisair", "sector": "Airlines", "base_price": 0.5},
        "STEQ.TN": {"name": "Société Tunisienne de l'Électricité et du Gaz", "sector": "Utilities", "base_price": 2.1},
    }
    
    @staticmethod
    async def get_tunisian_quote(symbol: str) -> MarketQuote:
        """Génère un cours réaliste pour une action tunisienne"""
        if symbol not in TunisianMarketService.TUNISIAN_STOCKS:
            raise ValueError(f"Unknown Tunisian stock: {symbol}")
        
        stock_info = TunisianMarketService.TUNISIAN_STOCKS[symbol]
        base_price = stock_info["base_price"]
        
        # Génération de prix réaliste avec volatilité
        import random
        volatility = 0.02  # 2% volatilité journalière
        change_percent = random.uniform(-volatility, volatility) * 100
        change = base_price * (change_percent / 100)
        current_price = base_price + change
        
        # Volume réaliste pour le marché tunisien
        sector = stock_info["sector"]
        if sector == "Banking":
            volume = random.randint(50000, 500000)
        elif sector == "Telecom":
            volume = random.randint(30000, 300000)
        else:
            volume = random.randint(10000, 100000)
        
        return MarketQuote(
            symbol=symbol,
            price=round(current_price, 3),
            change=round(change, 3),
            change_percent=round(change_percent, 2),
            volume=volume,
            timestamp=datetime.now()
        )
    
    @staticmethod
    async def get_tnd_forex_rates() -> Dict[str, float]:
        """Récupère les taux de change TND via Alpha Vantage"""
        rates = {}
        currencies = ["USD", "EUR", "GBP", "CHF"]
        
        try:
            for currency in currencies:
                forex_data = await MarketDataService.get_forex_rate("TND", currency)
                rates[f"TND/{currency}"] = forex_data["exchange_rate"]
                await asyncio.sleep(0.2)  # Rate limiting
        except Exception as e:
            logger.error(f"Error fetching TND forex rates: {e}")
            # Taux de secours (approximatifs au 1er mars 2026)
            rates = {
                "TND/USD": 0.32,
                "TND/EUR": 0.30,
                "TND/GBP": 0.26,
                "TND/CHF": 0.29
            }
        
        return rates
    
    @staticmethod
    async def get_bvmt_index() -> Dict:
        """Simule l'indice TUNINDEX de la BVMT"""
        import random
        
        # Valeur de base du TUNINDEX (approximative)
        base_index = 8250.0
        change_percent = random.uniform(-0.5, 0.5)
        current_value = base_index * (1 + change_percent / 100)
        
        return {
            "name": "TUNINDEX",
            "value": round(current_value, 2),
            "change": round(current_value - base_index, 2),
            "change_percent": round(change_percent, 2),
            "timestamp": datetime.now(),
            "market_cap": "18.5B TND",
            "volume": random.randint(5000000, 15000000)
        }
    
    @staticmethod
    def get_all_tunisian_stocks() -> List[Dict]:
        """Retourne la liste de toutes les actions tunisiennes disponibles"""
        return [
            {
                "symbol": symbol,
                "name": info["name"],
                "sector": info["sector"],
                "currency": "TND"
            }
            for symbol, info in TunisianMarketService.TUNISIAN_STOCKS.items()
        ]


class NewsService:
    """Service d'actualités financières avec support multi-API"""
    
    @staticmethod
    async def get_news_finnhub(symbol: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Récupère les actualités via Finnhub"""
        try:
            if not settings.FINNHUB_API_KEY:
                raise ValueError("Finnhub API key not configured")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                if symbol:
                    # Actualités spécifiques à un symbole
                    url = f"https://finnhub.io/api/v1/company-news"
                    today = datetime.now()
                    from_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
                    to_date = today.strftime("%Y-%m-%d")
                    params = {
                        "symbol": symbol,
                        "from": from_date,
                        "to": to_date,
                        "token": settings.FINNHUB_API_KEY
                    }
                else:
                    # Actualités générales du marché
                    url = f"https://finnhub.io/api/v1/news"
                    params = {
                        "category": "general",
                        "token": settings.FINNHUB_API_KEY
                    }
                
                response = await client.get(url, params=params)
                response.raise_for_status()
                news_data = response.json()
                
                articles = []
                for article in news_data[:limit]:
                    articles.append({
                        "id": str(article.get("id", "")),
                        "title": article.get("headline", ""),
                        "summary": article.get("summary", "")[:200],
                        "source": article.get("source", ""),
                        "url": article.get("url", ""),
                        "published_at": datetime.fromtimestamp(article.get("datetime", 0)),
                        "sentiment": article.get("sentiment", None),
                        "image": article.get("image", None)
                    })
                
                return articles
        except Exception as e:
            logger.error(f"Finnhub news error: {e}")
            raise
    
    @staticmethod
    async def get_news(symbol: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Récupère les actualités financières avec fallback"""
        # Essayer Finnhub d'abord
        if settings.FINNHUB_API_KEY:
            try:
                return await NewsService.get_news_finnhub(symbol, limit)
            except Exception as e:
                logger.warning(f"Finnhub news failed, falling back to yfinance: {e}")
        
        # Fallback sur yfinance
        try:
            if symbol:
                ticker = yf.Ticker(symbol)
                news = ticker.news[:limit]
            else:
                # Actualités générales du marché
                ticker = yf.Ticker("^GSPC")  # S&P 500
                news = ticker.news[:limit]
            
            articles = []
            for article in news:
                articles.append({
                    "id": article.get("uuid", ""),
                    "title": article.get("title", ""),
                    "summary": article.get("summary", "")[:200],
                    "source": article.get("publisher", ""),
                    "url": article.get("link", ""),
                    "published_at": datetime.fromtimestamp(article.get("providerPublishTime", 0)),
                    "sentiment": None,
                    "image": None
                })
            
            return articles
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []
    
    @staticmethod
    async def get_market_sentiment(symbol: str) -> Dict:
        """Récupère le sentiment de marché via Finnhub"""
        try:
            if not settings.FINNHUB_API_KEY:
                raise ValueError("Finnhub API key not configured")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                url = f"https://finnhub.io/api/v1/news-sentiment"
                params = {
                    "symbol": symbol,
                    "token": settings.FINNHUB_API_KEY
                }
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                return {
                    "symbol": symbol,
                    "sentiment_score": data.get("sentiment", {}).get("score", 0),
                    "bullish_percent": data.get("sentiment", {}).get("bullishPercent", 0),
                    "bearish_percent": data.get("sentiment", {}).get("bearishPercent", 0),
                    "buzz": data.get("buzz", {}),
                    "timestamp": datetime.now()
                }
        except Exception as e:
            logger.error(f"Market sentiment error for {symbol}: {e}")
            return {
                "symbol": symbol,
                "sentiment_score": 0,
                "bullish_percent": 50,
                "bearish_percent": 50,
                "buzz": {},
                "timestamp": datetime.now()
            }

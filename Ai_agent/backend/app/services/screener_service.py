"""
Service de screener d'actions avancé
Permet de filtrer et scanner le marché selon des critères personnalisés
"""

from typing import List, Dict, Optional
import yfinance as yf
from datetime import datetime
import logging
from ..services.technical_analysis_service import TechnicalAnalysisService

logger = logging.getLogger(__name__)


class StockScreenerService:
    """Service de filtrage et screening d'actions"""
    
    # Liste de valeurs mobilieres populaires pour le screening
    DEFAULT_UNIVERSE = [
        # Tech US
        "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "NFLX",
        # Finance
        "JPM", "BAC", "GS", "MS", "WFC",
        # ETFs populaires
        "SPY", "QQQ", "IWM", "DIA",
        # Actions tunisiennes
        "BIAT.TN", "STB.TN", "TT.TN", "ORANGE.TN", "POULINA.TN"
    ]
    
    @staticmethod
    async def screen_by_technical(
        criteria: Dict,
        universe: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Filtre les actions selon des critères techniques
        
        Critères supportés:
        - rsi_oversold: RSI < 30
        - rsi_overbought: RSI > 70
        - price_above_sma: Prix > SMA(période)
        - price_below_sma: Prix < SMA(période)
        - macd_bullish: MACD croise au-dessus du signal
        - macd_bearish: MACD croise en-dessous du signal
        - volume_surge: Volume > 1.5x moyenne
        """
        try:
            if universe is None:
                universe = StockScreenerService.DEFAULT_UNIVERSE
            
            results = []
            
            for symbol in universe:
                try:
                    # Calculer les indicateurs
                    indicators = await TechnicalAnalysisService.calculate_indicators(symbol)
                    
                    # Variables de match
                    matches = True
                    reasons = []
                    
                    # RSI Oversold
                    if criteria.get("rsi_oversold"):
                        if indicators['rsi'] >= 30:
                            matches = False
                        else:
                            reasons.append(f"RSI oversold ({indicators['rsi']:.1f})")
                    
                    # RSI Overbought
                    if criteria.get("rsi_overbought"):
                        if indicators['rsi'] <= 70:
                            matches = False
                        else:
                            reasons.append(f"RSI overbought ({indicators['rsi']:.1f})")
                    
                    # Prix au-dessus de SMA
                    if criteria.get("price_above_sma"):
                        sma_period = criteria.get("sma_period", 20)
                        sma_key = f"sma_{sma_period}"
                        if indicators.get(sma_key) and indicators['current_price'] <= indicators[sma_key]:
                            matches = False
                        else:
                            reasons.append(f"Price > SMA{sma_period}")
                    
                    # Prix en-dessous de SMA
                    if criteria.get("price_below_sma"):
                        sma_period = criteria.get("sma_period", 20)
                        sma_key = f"sma_{sma_period}"
                        if indicators.get(sma_key) and indicators['current_price'] >= indicators[sma_key]:
                            matches = False
                        else:
                            reasons.append(f"Price < SMA{sma_period}")
                    
                    # MACD Bullish
                    if criteria.get("macd_bullish"):
                        if indicators['macd'] <= indicators['macd_signal']:
                            matches = False
                        else:
                            reasons.append("MACD bullish")
                    
                    # MACD Bearish
                    if criteria.get("macd_bearish"):
                        if indicators['macd'] >= indicators['macd_signal']:
                            matches = False
                        else:
                            reasons.append("MACD bearish")
                    
                    # Volume surge
                    if criteria.get("volume_surge"):
                        if indicators.get('volume_sma'):
                            volume_ratio = indicators['current_price'] / indicators['volume_sma']
                            if volume_ratio < 1.5:
                                matches = False
                            else:
                                reasons.append(f"Volume surge ({volume_ratio:.1f}x)")
                    
                    # Prix min/max
                    if criteria.get("min_price"):
                        if indicators['current_price'] < criteria['min_price']:
                            matches = False
                    
                    if criteria.get("max_price"):
                        if indicators['current_price'] > criteria['max_price']:
                            matches = False
                    
                    # Si tous les critères sont remplis
                    if matches:
                        results.append({
                            "symbol": symbol,
                            "price": indicators['current_price'],
                            "rsi": indicators['rsi'],
                            "macd": indicators['macd'],
                            "volume": indicators.get('volume_sma', 0),
                            "reasons": reasons,
                            "indicators": indicators
                        })
                
                except Exception as e:
                    logger.warning(f"Failed to screen {symbol}: {e}")
                    continue
            
            # Trier par pertinence (nombre de raisons)
            results.sort(key=lambda x: len(x['reasons']), reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in stock screener: {e}")
            raise
    
    @staticmethod
    async def screen_momentum(
        min_change_percent: float = 5.0,
        period_days: int = 30,
        universe: Optional[List[str]] = None
    ) -> List[Dict]:
        """Trouve les actions avec le plus fort momentum"""
        try:
            if universe is None:
                universe = StockScreenerService.DEFAULT_UNIVERSE
            
            results = []
            
            for symbol in universe:
                try:
                    ticker = yf.Ticker(symbol)
                    history = ticker.history(period=f"{period_days}d")
                    
                    if len(history) < 2:
                        continue
                    
                    # Calculer le rendement sur la période
                    start_price = history['Close'].iloc[0]
                    end_price = history['Close'].iloc[-1]
                    total_return = ((end_price - start_price) / start_price) * 100
                    
                    # Filtrer selon le momentum minimum
                    if abs(total_return) >= min_change_percent:
                        results.append({
                            "symbol": symbol,
                            "current_price": float(end_price),
                            "start_price": float(start_price),
                            "total_return": float(total_return),
                            "period_days": period_days,
                            "momentum": "STRONG" if abs(total_return) > 15 else "MODERATE"
                        })
                
                except Exception as e:
                    logger.warning(f"Failed to calculate momentum for {symbol}: {e}")
                    continue
            
            # Trier par rendement absolu
            results.sort(key=lambda x: abs(x['total_return']), reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in momentum screener: {e}")
            raise
    
    @staticmethod
    async def screen_breakouts(
        period: str = "3mo",
        universe: Optional[List[str]] = None
    ) -> List[Dict]:
        """Détecte les breakouts (cassures de résistance)"""
        try:
            if universe is None:
                universe = StockScreenerService.DEFAULT_UNIVERSE
            
            results = []
            
            for symbol in universe:
                try:
                    # Récupérer support/résistance
                    levels = await TechnicalAnalysisService.get_support_resistance(symbol, period)
                    
                    current_price = levels['current_price']
                    nearest_resistance = levels.get('nearest_resistance')
                    
                    # Vérifier si proche de la résistance ou l'a cassée
                    if nearest_resistance:
                        distance = ((nearest_resistance - current_price) / current_price) * 100
                        
                        # Breakout si prix est à moins de 2% de la résistance
                        if -2 <= distance <= 2:
                            results.append({
                                "symbol": symbol,
                                "current_price": current_price,
                                "resistance_level": nearest_resistance,
                                "distance_to_resistance": distance,
                                "status": "BREAKOUT" if distance < 0 else "APPROACHING",
                                "support_levels": levels['support_levels'],
                                "resistance_levels": levels['resistance_levels']
                            })
                
                except Exception as e:
                    logger.warning(f"Failed to detect breakout for {symbol}: {e}")
                    continue
            
            # Trier : breakouts confirmés d'abord
            results.sort(key=lambda x: (x['status'] == "BREAKOUT", abs(x['distance_to_resistance'])))
            
            return results
            
        except Exception as e:
            logger.error(f"Error in breakout screener: {e}")
            raise
    
    @staticmethod
    async def screen_value(
        max_pe_ratio: float = 15.0,
        min_dividend_yield: float = 2.0,
        universe: Optional[List[str]] = None
    ) -> List[Dict]:
        """Screener pour actions value (valeur)"""
        try:
            if universe is None:
                universe = StockScreenerService.DEFAULT_UNIVERSE
            
            results = []
            
            for symbol in universe:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    
                    pe_ratio = info.get('trailingPE', float('inf'))
                    dividend_yield = info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0
                    market_cap = info.get('marketCap', 0)
                    
                    # Filtrer selon critères value
                    if pe_ratio <= max_pe_ratio and dividend_yield >= min_dividend_yield:
                        results.append({
                            "symbol": symbol,
                            "price": info.get('currentPrice', 0),
                            "pe_ratio": pe_ratio,
                            "dividend_yield": dividend_yield,
                            "market_cap": market_cap,
                            "sector": info.get('sector', 'Unknown'),
                            "value_score": (1 / pe_ratio) * dividend_yield if pe_ratio > 0 else 0
                        })
                
                except Exception as e:
                    logger.warning(f"Failed to screen {symbol} for value: {e}")
                    continue
            
            # Trier par value score
            results.sort(key=lambda x: x['value_score'], reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in value screener: {e}")
            raise
    
    @staticmethod
    async def top_gainers_losers(
        period: str = "1d",
        limit: int = 10,
        universe: Optional[List[str]] = None
    ) -> Dict:
        """Trouve les plus grandes hausses et baisses"""
        try:
            if universe is None:
                universe = StockScreenerService.DEFAULT_UNIVERSE
            
            stocks_data = []
            
            for symbol in universe:
                try:
                    ticker = yf.Ticker(symbol)
                    history = ticker.history(period=period)
                    
                    if len(history) < 2:
                        continue
                    
                    change_pct = ((history['Close'].iloc[-1] - history['Close'].iloc[0]) / 
                                 history['Close'].iloc[0]) * 100
                    
                    stocks_data.append({
                        "symbol": symbol,
                        "current_price": float(history['Close'].iloc[-1]),
                        "change_percent": float(change_pct),
                        "volume": float(history['Volume'].iloc[-1])
                    })
                
                except Exception as e:
                    logger.warning(f"Failed to get data for {symbol}: {e}")
                    continue
            
            # Trier
            stocks_data.sort(key=lambda x: x['change_percent'], reverse=True)
            
            return {
                "period": period,
                "top_gainers": stocks_data[:limit],
                "top_losers": stocks_data[-limit:][::-1],
                "total_screened": len(stocks_data)
            }
            
        except Exception as e:
            logger.error(f"Error finding top gainers/losers: {e}")
            raise


class PresetScreeners:
    """Screeners prédéfinis populaires"""
    
    @staticmethod
    async def swing_trading_setup() -> List[Dict]:
        """Screener pour swing trading (2-10 jours)"""
        criteria = {
            "rsi_oversold": False,
            "rsi_overbought": False,
            "price_above_sma": True,
            "sma_period": 20,
            "macd_bullish": True,
            "volume_surge": True
        }
        return await StockScreenerService.screen_by_technical(criteria)
    
    @staticmethod
    async def day_trading_setup() -> List[Dict]:
        """Screener pour day trading"""
        return await StockScreenerService.screen_momentum(
            min_change_percent=3.0,
            period_days=1
        )
    
    @staticmethod
    async def long_term_value() -> List[Dict]:
        """Screener pour investissement value long terme"""
        return await StockScreenerService.screen_value(
            max_pe_ratio=20.0,
            min_dividend_yield=1.5
        )
    
    @staticmethod
    async def breakout_trading() -> List[Dict]:
        """Screener pour trading de breakouts"""
        return await StockScreenerService.screen_breakouts(period="3mo")

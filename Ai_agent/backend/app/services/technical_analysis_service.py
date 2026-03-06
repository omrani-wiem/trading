"""
Service d'analyse technique avancée
Fournit des indicateurs techniques et signaux de trading
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import yfinance as yf
import ta
from ..services.market_service import MarketDataService
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalysisService:
    """Service d'analyse technique avec indicateurs avancés"""
    
    @staticmethod
    def calculate_indicators_from_df(df: pd.DataFrame) -> pd.DataFrame:
        """Calcule les indicateurs techniques sur un DataFrame existant"""
        try:
            if df.empty:
                raise ValueError("DataFrame is empty")
            
            # Assurer que nous avons les bonnes colonnes (minuscules et majuscules)
            if 'Close' not in df.columns and 'close' in df.columns:
                df = df.rename(columns={
                    'open': 'Open', 'high': 'High', 'low': 'Low', 
                    'close': 'Close', 'volume': 'Volume'
                })
            
            # Créer une copie pour ne pas modifier l'original
            df_result = df.copy()
            
            # === INDICATEURS DE TENDANCE ===
            # SMA (Simple Moving Average)
            df_result['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
            df_result['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
            if len(df) >= 200:
                df_result['SMA_200'] = ta.trend.sma_indicator(df['Close'], window=200)
            else:
                df_result['SMA_200'] = np.nan
            
            # EMA (Exponential Moving Average)
            df_result['EMA_12'] = ta.trend.ema_indicator(df['Close'], window=12)
            df_result['EMA_26'] = ta.trend.ema_indicator(df['Close'], window=26)
            
            # MACD
            macd = ta.trend.MACD(df['Close'])
            df_result['MACD'] = macd.macd()
            df_result['MACD_signal'] = macd.macd_signal()
            df_result['MACD_diff'] = macd.macd_diff()
            
            # === INDICATEURS DE MOMENTUM ===
            # RSI (Relative Strength Index)
            df_result['RSI'] = ta.momentum.rsi(df['Close'], window=14)
            
            # === INDICATEURS DE VOLATILITÉ ===
            # Bollinger Bands
            bollinger = ta.volatility.BollingerBands(df['Close'])
            df_result['BB_upper'] = bollinger.bollinger_hband()
            df_result['BB_middle'] = bollinger.bollinger_mavg()
            df_result['BB_lower'] = bollinger.bollinger_lband()
            
            # ATR (Average True Range)
            df_result['ATR'] = ta.volatility.average_true_range(df['High'], df['Low'], df['Close'])
            
            # ADX (Average Directional Index)
            adx_indicator = ta.trend.ADXIndicator(df['High'], df['Low'], df['Close'])
            df_result['ADX'] = adx_indicator.adx()
            
            # === INDICATEURS DE VOLUME ===
            # Volume SMA
            df_result['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
            
            return df_result
            
        except Exception as e:
            logger.error(f"Error calculating indicators from DataFrame: {e}")
            raise
    
    @staticmethod
    async def calculate_indicators(symbol: str, period: str = "3mo", interval: str = "1d") -> Dict:
        """Calcule tous les indicateurs techniques pour un symbole"""
        try:
            # Récupérer les données historiques
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                raise ValueError(f"No data available for {symbol}")
            
            # Calculer tous les indicateurs
            indicators = {}
            
            # === INDICATEURS DE TENDANCE ===
            # SMA (Simple Moving Average)
            indicators['sma_20'] = float(ta.trend.sma_indicator(df['Close'], window=20).iloc[-1])
            indicators['sma_50'] = float(ta.trend.sma_indicator(df['Close'], window=50).iloc[-1])
            indicators['sma_200'] = float(ta.trend.sma_indicator(df['Close'], window=200).iloc[-1]) if len(df) >= 200 else None
            
            # EMA (Exponential Moving Average)
            indicators['ema_12'] = float(ta.trend.ema_indicator(df['Close'], window=12).iloc[-1])
            indicators['ema_26'] = float(ta.trend.ema_indicator(df['Close'], window=26).iloc[-1])
            
            # MACD
            macd = ta.trend.MACD(df['Close'])
            indicators['macd'] = float(macd.macd().iloc[-1])
            indicators['macd_signal'] = float(macd.macd_signal().iloc[-1])
            indicators['macd_diff'] = float(macd.macd_diff().iloc[-1])
            
            # ADX (Average Directional Index)
            adx = ta.trend.ADXIndicator(df['High'], df['Low'], df['Close'])
            indicators['adx'] = float(adx.adx().iloc[-1])
            
            # === INDICATEURS DE MOMENTUM ===
            # RSI (Relative Strength Index)
            indicators['rsi'] = float(ta.momentum.rsi(df['Close'], window=14).iloc[-1])
            
            # Stochastic Oscillator
            stoch = ta.momentum.StochasticOscillator(df['High'], df['Low'], df['Close'])
            indicators['stoch_k'] = float(stoch.stoch().iloc[-1])
            indicators['stoch_d'] = float(stoch.stoch_signal().iloc[-1])
            
            # Williams %R
            indicators['williams_r'] = float(ta.momentum.williams_r(df['High'], df['Low'], df['Close']).iloc[-1])
            
            # === INDICATEURS DE VOLATILITÉ ===
            # Bollinger Bands
            bollinger = ta.volatility.BollingerBands(df['Close'])
            indicators['bb_upper'] = float(bollinger.bollinger_hband().iloc[-1])
            indicators['bb_middle'] = float(bollinger.bollinger_mavg().iloc[-1])
            indicators['bb_lower'] = float(bollinger.bollinger_lband().iloc[-1])
            indicators['bb_width'] = float(bollinger.bollinger_wband().iloc[-1])
            
            # ATR (Average True Range)
            indicators['atr'] = float(ta.volatility.average_true_range(df['High'], df['Low'], df['Close']).iloc[-1])
            
            # === INDICATEURS DE VOLUME ===
            # Volume SMA
            indicators['volume_sma'] = float(df['Volume'].rolling(window=20).mean().iloc[-1])
            
            # OBV (On-Balance Volume)
            indicators['obv'] = float(ta.volume.on_balance_volume(df['Close'], df['Volume']).iloc[-1])
            
            # === PRIX ACTUEL ===
            indicators['current_price'] = float(df['Close'].iloc[-1])
            indicators['previous_close'] = float(df['Close'].iloc[-2])
            indicators['high_52w'] = float(df['High'].tail(252).max()) if len(df) >= 252 else float(df['High'].max())
            indicators['low_52w'] = float(df['Low'].tail(252).min()) if len(df) >= 252 else float(df['Low'].min())
            
            return indicators
            
        except Exception as e:
            logger.error(f"Error calculating indicators for {symbol}: {e}")
            raise
    
    @staticmethod
    async def generate_signals(symbol: str) -> Dict:
        """Génère des signaux d'achat/vente basés sur l'analyse technique"""
        try:
            indicators = await TechnicalAnalysisService.calculate_indicators(symbol)
            
            signals = {
                "symbol": symbol,
                "timestamp": datetime.now().isoformat(),
                "overall_signal": "NEUTRAL",
                "confidence": 0.0,
                "signals_detail": []
            }
            
            buy_signals = 0
            sell_signals = 0
            total_signals = 0
            
            # === SIGNAL RSI ===
            if indicators['rsi'] < 30:
                signals['signals_detail'].append({
                    "indicator": "RSI",
                    "signal": "BUY",
                    "reason": f"RSI oversold ({indicators['rsi']:.2f} < 30)",
                    "strength": "STRONG"
                })
                buy_signals += 2
                total_signals += 2
            elif indicators['rsi'] > 70:
                signals['signals_detail'].append({
                    "indicator": "RSI",
                    "signal": "SELL",
                    "reason": f"RSI overbought ({indicators['rsi']:.2f} > 70)",
                    "strength": "STRONG"
                })
                sell_signals += 2
                total_signals += 2
            else:
                signals['signals_detail'].append({
                    "indicator": "RSI",
                    "signal": "NEUTRAL",
                    "reason": f"RSI neutral ({indicators['rsi']:.2f})",
                    "strength": "WEAK"
                })
                total_signals += 1
            
            # === SIGNAL MACD ===
            if indicators['macd'] > indicators['macd_signal'] and indicators['macd_diff'] > 0:
                signals['signals_detail'].append({
                    "indicator": "MACD",
                    "signal": "BUY",
                    "reason": "MACD bullish crossover",
                    "strength": "MEDIUM"
                })
                buy_signals += 1
                total_signals += 1
            elif indicators['macd'] < indicators['macd_signal'] and indicators['macd_diff'] < 0:
                signals['signals_detail'].append({
                    "indicator": "MACD",
                    "signal": "SELL",
                    "reason": "MACD bearish crossover",
                    "strength": "MEDIUM"
                })
                sell_signals += 1
                total_signals += 1
            
            # === SIGNAL MOYENNES MOBILES ===
            current_price = indicators['current_price']
            if current_price > indicators['sma_20'] > indicators['sma_50']:
                signals['signals_detail'].append({
                    "indicator": "Moving Averages",
                    "signal": "BUY",
                    "reason": "Price above SMA20 and SMA50 (uptrend)",
                    "strength": "MEDIUM"
                })
                buy_signals += 1
                total_signals += 1
            elif current_price < indicators['sma_20'] < indicators['sma_50']:
                signals['signals_detail'].append({
                    "indicator": "Moving Averages",
                    "signal": "SELL",
                    "reason": "Price below SMA20 and SMA50 (downtrend)",
                    "strength": "MEDIUM"
                })
                sell_signals += 1
                total_signals += 1
            
            # === SIGNAL BOLLINGER BANDS ===
            if current_price <= indicators['bb_lower']:
                signals['signals_detail'].append({
                    "indicator": "Bollinger Bands",
                    "signal": "BUY",
                    "reason": "Price at lower Bollinger Band (oversold)",
                    "strength": "MEDIUM"
                })
                buy_signals += 1
                total_signals += 1
            elif current_price >= indicators['bb_upper']:
                signals['signals_detail'].append({
                    "indicator": "Bollinger Bands",
                    "signal": "SELL",
                    "reason": "Price at upper Bollinger Band (overbought)",
                    "strength": "MEDIUM"
                })
                sell_signals += 1
                total_signals += 1
            
            # === SIGNAL STOCHASTIQUE ===
            if indicators['stoch_k'] < 20 and indicators['stoch_d'] < 20:
                signals['signals_detail'].append({
                    "indicator": "Stochastic",
                    "signal": "BUY",
                    "reason": f"Stochastic oversold (K={indicators['stoch_k']:.1f}, D={indicators['stoch_d']:.1f})",
                    "strength": "MEDIUM"
                })
                buy_signals += 1
                total_signals += 1
            elif indicators['stoch_k'] > 80 and indicators['stoch_d'] > 80:
                signals['signals_detail'].append({
                    "indicator": "Stochastic",
                    "signal": "SELL",
                    "reason": f"Stochastic overbought (K={indicators['stoch_k']:.1f}, D={indicators['stoch_d']:.1f})",
                    "strength": "MEDIUM"
                })
                sell_signals += 1
                total_signals += 1
            
            # === SIGNAL ADX (Force de tendance) ===
            if indicators['adx'] > 25:
                trend_info = "strong trend"
            else:
                trend_info = "weak trend"
            
            signals['signals_detail'].append({
                "indicator": "ADX",
                "signal": "INFO",
                "reason": f"ADX {indicators['adx']:.1f} indicates {trend_info}",
                "strength": "INFO"
            })
            
            # === CALCUL DU SIGNAL GLOBAL ===
            if total_signals > 0:
                buy_ratio = buy_signals / total_signals
                sell_ratio = sell_signals / total_signals
                
                if buy_ratio > 0.6:
                    signals['overall_signal'] = "STRONG_BUY"
                    signals['confidence'] = buy_ratio
                elif buy_ratio > 0.4:
                    signals['overall_signal'] = "BUY"
                    signals['confidence'] = buy_ratio
                elif sell_ratio > 0.6:
                    signals['overall_signal'] = "STRONG_SELL"
                    signals['confidence'] = sell_ratio
                elif sell_ratio > 0.4:
                    signals['overall_signal'] = "SELL"
                    signals['confidence'] = sell_ratio
                else:
                    signals['overall_signal'] = "NEUTRAL"
                    signals['confidence'] = 0.5
            
            # Ajouter les indicateurs bruts
            signals['indicators'] = indicators
            
            return signals
            
        except Exception as e:
            logger.error(f"Error generating signals for {symbol}: {e}")
            raise
    
    @staticmethod
    async def get_support_resistance(symbol: str, period: str = "6mo") -> Dict:
        """Identifie les niveaux de support et résistance"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")
            
            if df.empty:
                raise ValueError(f"No data available for {symbol}")
            
            # Méthode simple : utiliser les pivots
            highs = df['High'].values
            lows = df['Low'].values
            
            # Trouver les pics (résistances potentielles)
            resistance_levels = []
            for i in range(2, len(highs) - 2):
                if highs[i] > highs[i-1] and highs[i] > highs[i-2] and \
                   highs[i] > highs[i+1] and highs[i] > highs[i+2]:
                    resistance_levels.append(float(highs[i]))
            
            # Trouver les creux (supports potentiels)
            support_levels = []
            for i in range(2, len(lows) - 2):
                if lows[i] < lows[i-1] and lows[i] < lows[i-2] and \
                   lows[i] < lows[i+1] and lows[i] < lows[i+2]:
                    support_levels.append(float(lows[i]))
            
            # Garder les niveaux les plus significatifs
            current_price = float(df['Close'].iloc[-1])
            
            # Résistances au-dessus du prix actuel
            resistances_above = sorted([r for r in resistance_levels if r > current_price])[:3]
            
            # Supports en-dessous du prix actuel
            supports_below = sorted([s for s in support_levels if s < current_price], reverse=True)[:3]
            
            return {
                "symbol": symbol,
                "current_price": current_price,
                "resistance_levels": resistances_above,
                "support_levels": supports_below,
                "nearest_resistance": resistances_above[0] if resistances_above else None,
                "nearest_support": supports_below[0] if supports_below else None,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating support/resistance for {symbol}: {e}")
            raise
    
    @staticmethod
    async def calculate_risk_reward(
        entry_price: float,
        stop_loss: float,
        take_profit: float
    ) -> Dict:
        """Calcule le ratio risque/récompense"""
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)
        
        if risk == 0:
            raise ValueError("Risk cannot be zero (stop loss too close to entry)")
        
        ratio = reward / risk
        
        return {
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "risk": risk,
            "reward": reward,
            "risk_reward_ratio": ratio,
            "recommendation": "GOOD" if ratio >= 2 else "ACCEPTABLE" if ratio >= 1.5 else "POOR"
        }
    
    @staticmethod
    async def calculate_position_size(
        account_balance: float,
        risk_percentage: float,
        entry_price: float,
        stop_loss: float
    ) -> Dict:
        """Calcule la taille de position optimale"""
        
        if risk_percentage <= 0 or risk_percentage > 100:
            raise ValueError("Risk percentage must be between 0 and 100")
        
        # Montant à risquer
        risk_amount = account_balance * (risk_percentage / 100)
        
        # Risque par action
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            raise ValueError("Stop loss cannot equal entry price")
        
        # Nombre d'actions
        position_size = int(risk_amount / risk_per_share)
        
        # Coût total
        total_cost = position_size * entry_price
        
        return {
            "account_balance": account_balance,
            "risk_percentage": risk_percentage,
            "risk_amount": risk_amount,
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "risk_per_share": risk_per_share,
            "recommended_shares": position_size,
            "total_cost": total_cost,
            "remaining_balance": account_balance - total_cost,
            "actual_risk_percentage": (risk_amount / account_balance) * 100
        }


class PatternRecognitionService:
    """Service de reconnaissance de patterns techniques"""
    
    @staticmethod
    async def detect_patterns(symbol: str, period: str = "3mo") -> Dict:
        """Détecte les patterns de chandelier classiques"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")
            
            if len(df) < 10:
                raise ValueError("Not enough data for pattern recognition")
            
            patterns_detected = []
            
            # Prendre les 10 dernières bougies
            recent_data = df.tail(10)
            
            # === PATTERN: DOJI ===
            last_candle = recent_data.iloc[-1]
            body = abs(last_candle['Close'] - last_candle['Open'])
            full_range = last_candle['High'] - last_candle['Low']
            
            if body < (full_range * 0.1) and full_range > 0:
                patterns_detected.append({
                    "pattern": "Doji",
                    "type": "REVERSAL",
                    "signal": "Indecision - possible reversal",
                    "reliability": "MEDIUM"
                })
            
            # === PATTERN: HAMMER / HANGING MAN ===
            lower_shadow = last_candle['Open'] - last_candle['Low'] if last_candle['Close'] > last_candle['Open'] else last_candle['Close'] - last_candle['Low']
            upper_shadow = last_candle['High'] - last_candle['Close'] if last_candle['Close'] > last_candle['Open'] else last_candle['High'] - last_candle['Open']
            
            if lower_shadow > (body * 2) and upper_shadow < body:
                patterns_detected.append({
                    "pattern": "Hammer",
                    "type": "BULLISH_REVERSAL",
                    "signal": "Potential bullish reversal",
                    "reliability": "HIGH"
                })
            
            # === PATTERN: SHOOTING STAR ===
            if upper_shadow > (body * 2) and lower_shadow < body:
                patterns_detected.append({
                    "pattern": "Shooting Star",
                    "type": "BEARISH_REVERSAL",
                    "signal": "Potential bearish reversal",
                    "reliability": "HIGH"
                })
            
            # === PATTERN: ENGULFING ===
            if len(recent_data) >= 2:
                prev_candle = recent_data.iloc[-2]
                
                # Bullish Engulfing
                if (prev_candle['Close'] < prev_candle['Open'] and  # Bougie rouge précédente
                    last_candle['Close'] > last_candle['Open'] and   # Bougie verte actuelle
                    last_candle['Open'] <= prev_candle['Close'] and
                    last_candle['Close'] >= prev_candle['Open']):
                    patterns_detected.append({
                        "pattern": "Bullish Engulfing",
                        "type": "BULLISH_REVERSAL",
                        "signal": "Strong bullish reversal signal",
                        "reliability": "HIGH"
                    })
                
                # Bearish Engulfing
                if (prev_candle['Close'] > prev_candle['Open'] and  # Bougie verte précédente
                    last_candle['Close'] < last_candle['Open'] and   # Bougie rouge actuelle
                    last_candle['Open'] >= prev_candle['Close'] and
                    last_candle['Close'] <= prev_candle['Open']):
                    patterns_detected.append({
                        "pattern": "Bearish Engulfing",
                        "type": "BEARISH_REVERSAL",
                        "signal": "Strong bearish reversal signal",
                        "reliability": "HIGH"
                    })
            
            # === PATTERN: GOLDEN CROSS / DEATH CROSS (moyennes mobiles) ===
            if len(df) >= 200:
                sma_50 = df['Close'].rolling(window=50).mean()
                sma_200 = df['Close'].rolling(window=200).mean()
                
                # Golden Cross (SMA50 croise au-dessus SMA200)
                if sma_50.iloc[-2] <= sma_200.iloc[-2] and sma_50.iloc[-1] > sma_200.iloc[-1]:
                    patterns_detected.append({
                        "pattern": "Golden Cross",
                        "type": "BULLISH_LONG_TERM",
                        "signal": "Major bullish signal - long-term uptrend",
                        "reliability": "VERY_HIGH"
                    })
                
                # Death Cross (SMA50 croise en-dessous SMA200)
                if sma_50.iloc[-2] >= sma_200.iloc[-2] and sma_50.iloc[-1] < sma_200.iloc[-1]:
                    patterns_detected.append({
                        "pattern": "Death Cross",
                        "type": "BEARISH_LONG_TERM",
                        "signal": "Major bearish signal - long-term downtrend",
                        "reliability": "VERY_HIGH"
                    })
            
            return {
                "symbol": symbol,
                "patterns_detected": patterns_detected,
                "count": len(patterns_detected),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error detecting patterns for {symbol}: {e}")
            raise

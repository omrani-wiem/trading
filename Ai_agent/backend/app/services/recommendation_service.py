"""
Service de recommandation pour conseiller les utilisateurs sur les achats/ventes
"""

import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime, timedelta
import logging
from .technical_analysis_service import TechnicalAnalysisService

logger = logging.getLogger(__name__)


class RecommendationService:
    """Service d'analyse et de recommandation de trading"""
    
    @staticmethod
    async def get_recommendations(symbols: List[str] = None) -> List[Dict]:
        """
        Génère des recommandations d'achat/vente pour une liste de symboles
        """
        if not symbols:
            # Symboles par défaut (actions populaires)
            symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM']
        
        recommendations = []
        
        for symbol in symbols:
            try:
                logger.info(f"Analyzing {symbol}...")
                rec = await RecommendationService._analyze_symbol(symbol)
                if rec:
                    recommendations.append(rec)
            except Exception as e:
                logger.error(f"Error analyzing {symbol}: {e}")
                continue
        
        # Trier par score de recommandation
        recommendations.sort(key=lambda x: abs(x['score']), reverse=True)
        
        return recommendations
    
    @staticmethod
    async def _analyze_symbol(symbol: str) -> Dict:
        """Analyse un symbole et génère une recommandation"""
        try:
            # Récupérer les données historiques
            ticker = yf.Ticker(symbol)
            df = ticker.history(period='3mo', interval='1d')
            
            if df.empty or len(df) < 50:
                return None
            
            # Calculer les indicateurs
            df_with_indicators = TechnicalAnalysisService.calculate_indicators_from_df(df)
            
            # Obtenir les informations de l'action
            info = ticker.info
            
            # Extraire les indicateurs de la dernière ligne
            last_row = df_with_indicators.iloc[-1]
            current_price = float(last_row['Close'])
            
            indicators = {
                'current_price': current_price,
                'rsi': float(last_row['RSI']) if pd.notna(last_row['RSI']) else 50,
                'macd': float(last_row['MACD']) if pd.notna(last_row['MACD']) else 0,
                'macd_signal': float(last_row['MACD_signal']) if pd.notna(last_row['MACD_signal']) else 0,
                'macd_diff': float(last_row['MACD_diff']) if pd.notna(last_row['MACD_diff']) else 0,
                'sma_20': float(last_row['SMA_20']) if pd.notna(last_row['SMA_20']) else current_price,
                'sma_50': float(last_row['SMA_50']) if pd.notna(last_row['SMA_50']) else current_price,
                'sma_200': float(last_row['SMA_200']) if pd.notna(last_row['SMA_200']) else current_price,
                'bb_upper': float(last_row['BB_upper']) if pd.notna(last_row['BB_upper']) else current_price,
                'bb_middle': float(last_row['BB_middle']) if pd.notna(last_row['BB_middle']) else current_price,
                'bb_lower': float(last_row['BB_lower']) if pd.notna(last_row['BB_lower']) else current_price,
                'adx': float(last_row['ADX']) if pd.notna(last_row['ADX']) else 0,
                'volume_sma': float(last_row['Volume_SMA']) if pd.notna(last_row['Volume_SMA']) else float(last_row['Volume'])
            }
            
            # === ANALYSE TECHNIQUE ===
            signals = []
            score = 0  # Score de -100 (vente forte) à +100 (achat fort)
            
            # 1. Analyse RSI
            rsi = indicators['rsi']
            if rsi < 30:
                signals.append({
                    'indicator': 'RSI',
                    'signal': 'BUY',
                    'reason': f'RSI survente à {rsi:.1f}',
                    'strength': 'STRONG'
                })
                score += 25
            elif rsi < 40:
                signals.append({
                    'indicator': 'RSI',
                    'signal': 'BUY',
                    'reason': f'RSI faible à {rsi:.1f}',
                    'strength': 'MODERATE'
                })
                score += 15
            elif rsi > 70:
                signals.append({
                    'indicator': 'RSI',
                    'signal': 'SELL',
                    'reason': f'RSI surachat à {rsi:.1f}',
                    'strength': 'STRONG'
                })
                score -= 25
            elif rsi > 60:
                signals.append({
                    'indicator': 'RSI',
                    'signal': 'SELL',
                    'reason': f'RSI élevé à {rsi:.1f}',
                    'strength': 'MODERATE'
                })
                score -= 15
            
            # 2. Analyse MACD
            macd = indicators['macd']
            macd_signal = indicators['macd_signal']
            macd_diff = indicators['macd_diff']
            
            if macd_diff > 0 and macd > macd_signal:
                signals.append({
                    'indicator': 'MACD',
                    'signal': 'BUY',
                    'reason': 'MACD positif et au-dessus du signal',
                    'strength': 'MODERATE'
                })
                score += 20
            elif macd_diff < 0 and macd < macd_signal:
                signals.append({
                    'indicator': 'MACD',
                    'signal': 'SELL',
                    'reason': 'MACD négatif et en-dessous du signal',
                    'strength': 'MODERATE'
                })
                score -= 20
            
            # 3. Analyse des moyennes mobiles
            sma_20 = indicators['sma_20']
            sma_50 = indicators['sma_50']
            sma_200 = indicators.get('sma_200')
            
            # Croix dorée / Croix de la mort
            if sma_20 > sma_50:
                if sma_200 and current_price > sma_200:
                    signals.append({
                        'indicator': 'SMA',
                        'signal': 'BUY',
                        'reason': 'Tendance haussière confirmée (SMA 20 > 50 > 200)',
                        'strength': 'STRONG'
                    })
                    score += 20
                else:
                    signals.append({
                        'indicator': 'SMA',
                        'signal': 'BUY',
                        'reason': 'Tendance haussière court terme',
                        'strength': 'MODERATE'
                    })
                    score += 10
            elif sma_20 < sma_50:
                if sma_200 and current_price < sma_200:
                    signals.append({
                        'indicator': 'SMA',
                        'signal': 'SELL',
                        'reason': 'Tendance baissière confirmée (SMA 20 < 50 < 200)',
                        'strength': 'STRONG'
                    })
                    score -= 20
                else:
                    signals.append({
                        'indicator': 'SMA',
                        'signal': 'SELL',
                        'reason': 'Tendance baissière court terme',
                        'strength': 'MODERATE'
                    })
                    score -= 10
            
            # 4. Analyse Bollinger Bands
            bb_upper = indicators['bb_upper']
            bb_lower = indicators['bb_lower']
            bb_middle = indicators['bb_middle']
            
            if current_price < bb_lower:
                signals.append({
                    'indicator': 'Bollinger Bands',
                    'signal': 'BUY',
                    'reason': 'Prix en dessous de la bande inférieure',
                    'strength': 'MODERATE'
                })
                score += 15
            elif current_price > bb_upper:
                signals.append({
                    'indicator': 'Bollinger Bands',
                    'signal': 'SELL',
                    'reason': 'Prix au-dessus de la bande supérieure',
                    'strength': 'MODERATE'
                })
                score -= 15
            
            # 5. Analyse ADX (Tendance)
            adx = indicators['adx']
            if adx > 25:
                trend_strength = 'forte' if adx > 40 else 'modérée'
                note = f"Tendance {trend_strength} (ADX: {adx:.1f})"
                if score > 0:
                    signals.append({
                        'indicator': 'ADX',
                        'signal': 'BUY',
                        'reason': note,
                        'strength': 'INFO'
                    })
                elif score < 0:
                    signals.append({
                        'indicator': 'ADX',
                        'signal': 'SELL',
                        'reason': note,
                        'strength': 'INFO'
                    })
            
            # 6. Analyse de volume
            volume_sma = indicators['volume_sma']
            current_volume = df['Volume'].iloc[-1]
            
            if current_volume > volume_sma * 1.5:
                signals.append({
                    'indicator': 'Volume',
                    'signal': 'INFO',
                    'reason': f'Volume élevé: {current_volume/1e6:.1f}M (moy: {volume_sma/1e6:.1f}M)',
                    'strength': 'INFO'
                })
            
            # === ANALYSE FONDAMENTALE ===
            pe_ratio = info.get('forwardPE') or info.get('trailingPE')
            market_cap = info.get('marketCap')
            
            # Déterminer la recommandation finale
            if score >= 40:
                recommendation = 'ACHAT FORT'
                action = 'BUY'
            elif score >= 20:
                recommendation = 'ACHAT'
                action = 'BUY'
            elif score >= 10:
                recommendation = 'ACHAT MODÉRÉ'
                action = 'BUY'
            elif score <= -40:
                recommendation = 'VENTE FORTE'
                action = 'SELL'
            elif score <= -20:
                recommendation = 'VENTE'
                action = 'SELL'
            elif score <= -10:
                recommendation = 'VENTE MODÉRÉE'
                action = 'SELL'
            else:
                recommendation = 'NEUTRE'
                action = 'HOLD'
            
            # Calculer le prix cible suggéré
            target_price = None
            stop_loss = None
            
            if action == 'BUY':
                # Prix cible à +10% en utilisant la résistance (BB upper)
                target_price = current_price * 1.10
                # Stop loss à -5%
                stop_loss = current_price * 0.95
            elif action == 'SELL':
                # Prix cible à -10%
                target_price = current_price * 0.90
                # Stop loss à +5%
                stop_loss = current_price * 1.05
            
            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'current_price': current_price,
                'recommendation': recommendation,
                'action': action,
                'score': score,
                'signals': signals,
                'target_price': target_price,
                'stop_loss': stop_loss,
                'pe_ratio': pe_ratio,
                'market_cap': market_cap,
                'sector': info.get('sector'),
                'industry': info.get('industry'),
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in _analyze_symbol for {symbol}: {e}")
            return None
    
    @staticmethod
    async def get_watchlist_recommendations(user_symbols: List[str]) -> List[Dict]:
        """
        Génère des recommandations pour les symboles de la watchlist de l'utilisateur
        """
        return await RecommendationService.get_recommendations(user_symbols)

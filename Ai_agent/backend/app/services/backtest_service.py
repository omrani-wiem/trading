import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import datetime
from ..models.schemas import BacktestCreate, BacktestResult
from .market_service import MarketDataService
import logging

logger = logging.getLogger(__name__)


class BacktestService:
    """Service de backtest de stratégies de trading"""
    
    @staticmethod
    async def run_backtest(backtest_data: BacktestCreate) -> BacktestResult:
        """Exécute un backtest sur une stratégie"""
        try:
            # Récupérer les données historiques
            market_service = MarketDataService()
            all_data = {}
            
            for symbol in backtest_data.symbols:
                data = await market_service.get_historical_data(
                    symbol=symbol,
                    interval=backtest_data.timeframe,
                    period="max"
                )
                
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
                df = df[(df.index >= backtest_data.start_date) & (df.index <= backtest_data.end_date)]
                all_data[symbol] = df
            
            # Simuler l'exécution de la stratégie
            results = BacktestService._simulate_strategy(
                all_data,
                backtest_data.initial_capital
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Backtest error: {e}")
            raise
    
    @staticmethod
    def _simulate_strategy(data: Dict[str, pd.DataFrame], initial_capital: float) -> BacktestResult:
        """Simule une stratégie simple (SMA crossover)"""
        
        # Stratégie simple: Croisement de moyennes mobiles
        capital = initial_capital
        position = 0
        trades = []
        equity_curve = [initial_capital]
        
        # Utiliser le premier symbole pour la démo
        symbol = list(data.keys())[0]
        df = data[symbol].copy()
        
        # Calculer les moyennes mobiles
        df['SMA_20'] = df['close'].rolling(window=20).mean()
        df['SMA_50'] = df['close'].rolling(window=50).mean()
        
        # Signaux
        df['signal'] = 0
        df.loc[df['SMA_20'] > df['SMA_50'], 'signal'] = 1  # Achat
        df.loc[df['SMA_20'] < df['SMA_50'], 'signal'] = -1  # Vente
        
        # Simuler les trades
        for i in range(1, len(df)):
            if df['signal'].iloc[i] == 1 and position == 0:
                # Achat
                position = capital / df['close'].iloc[i]
                entry_price = df['close'].iloc[i]
                trades.append({'type': 'buy', 'price': entry_price})
                
            elif df['signal'].iloc[i] == -1 and position > 0:
                # Vente
                exit_price = df['close'].iloc[i]
                capital = position * exit_price
                pnl = capital - initial_capital
                trades.append({'type': 'sell', 'price': exit_price, 'pnl': pnl})
                position = 0
                equity_curve.append(capital)
        
        # Calculer les métriques
        total_trades = len([t for t in trades if t['type'] == 'sell'])
        winning_trades = len([t for t in trades if t['type'] == 'sell' and t.get('pnl', 0) > 0])
        losing_trades = total_trades - winning_trades
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_return = capital - initial_capital
        total_return_percent = (total_return / initial_capital) * 100
        
        # Calculer le Sharpe Ratio
        returns = pd.Series(equity_curve).pct_change().dropna()
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if len(returns) > 0 else 0
        
        # Calculer le Maximum Drawdown
        equity_series = pd.Series(equity_curve)
        cummax = equity_series.cummax()
        drawdown = (equity_series - cummax) / cummax
        max_drawdown = abs(drawdown.min())
        max_drawdown_percent = max_drawdown * 100
        
        # Profit Factor
        winning_pnl = sum([t.get('pnl', 0) for t in trades if t['type'] == 'sell' and t.get('pnl', 0) > 0])
        losing_pnl = abs(sum([t.get('pnl', 0) for t in trades if t['type'] == 'sell' and t.get('pnl', 0) < 0]))
        profit_factor = (winning_pnl / losing_pnl) if losing_pnl > 0 else 0
        
        average_trade = total_return / total_trades if total_trades > 0 else 0
        
        return BacktestResult(
            total_return=total_return,
            total_return_percent=total_return_percent,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown * initial_capital,
            max_drawdown_percent=max_drawdown_percent,
            win_rate=win_rate,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            profit_factor=profit_factor,
            average_trade=average_trade
        )


class TechnicalAnalysisService:
    """Service d'analyse technique"""
    
    @staticmethod
    def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Calcule les indicateurs techniques"""
        
        # RSI (Relative Strength Index)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        
        # Bollinger Bands
        df['BB_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
        df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
        
        # Moving Averages
        df['SMA_20'] = df['close'].rolling(window=20).mean()
        df['SMA_50'] = df['close'].rolling(window=50).mean()
        df['SMA_200'] = df['close'].rolling(window=200).mean()
        df['EMA_12'] = df['close'].ewm(span=12, adjust=False).mean()
        df['EMA_26'] = df['close'].ewm(span=26, adjust=False).mean()
        
        # Volume indicators
        df['Volume_SMA'] = df['volume'].rolling(window=20).mean()
        
        # ATR (Average True Range)
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = ranges.max(axis=1)
        df['ATR'] = true_range.rolling(14).mean()
        
        return df
    
    @staticmethod
    def generate_signals(df: pd.DataFrame) -> List[Dict]:
        """Génère des signaux de trading"""
        signals = []
        
        latest = df.iloc[-1]
        
        # Signal RSI
        if latest['RSI'] < 30:
            signals.append({
                'type': 'buy',
                'indicator': 'RSI',
                'reason': 'Survente (RSI < 30)',
                'strength': 'strong'
            })
        elif latest['RSI'] > 70:
            signals.append({
                'type': 'sell',
                'indicator': 'RSI',
                'reason': 'Surachat (RSI > 70)',
                'strength': 'strong'
            })
        
        # Signal MACD
        if latest['MACD'] > latest['MACD_signal']:
            signals.append({
                'type': 'buy',
                'indicator': 'MACD',
                'reason': 'MACD au-dessus du signal',
                'strength': 'medium'
            })
        else:
            signals.append({
                'type': 'sell',
                'indicator': 'MACD',
                'reason': 'MACD en-dessous du signal',
                'strength': 'medium'
            })
        
        # Signal Bollinger Bands
        if latest['close'] < latest['BB_lower']:
            signals.append({
                'type': 'buy',
                'indicator': 'Bollinger',
                'reason': 'Prix sous la bande inférieure',
                'strength': 'medium'
            })
        elif latest['close'] > latest['BB_upper']:
            signals.append({
                'type': 'sell',
                'indicator': 'Bollinger',
                'reason': 'Prix au-dessus de la bande supérieure',
                'strength': 'medium'
            })
        
        return signals

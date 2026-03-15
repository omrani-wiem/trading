"""
Service de prédiction des prix avec ARIMA
Prédiction sur 5 jours ouvrables avec métriques
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error, mean_absolute_error
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)


class PredictionService:
    """Service de prédiction des prix basé sur ARIMA"""
    
    @staticmethod
    def prepare_training_data(ts_df: pd.DataFrame, 
                            test_size: float = 0.2) -> Tuple[pd.Series, pd.Series]:
        """
        Sépare les données en train/test
        """
        n = len(ts_df)
        split_idx = int(n * (1 - test_size))
        
        train_data = ts_df['close'][:split_idx]
        test_data = ts_df['close'][split_idx:]
        
        return train_data, test_data
    
    @staticmethod
    def fit_arima_model(train_data: pd.Series, order: Tuple = (1, 1, 1)) -> ARIMA:
        """
        Entraîne un modèle ARIMA
        
        Args:
            train_data: Série temporelle d'entraînement
            order: (p, d, q) - paramètres ARIMA
        
        Returns:
            Modèle ARIMA entraîné
        """
        try:
            model = ARIMA(train_data, order=order)
            results = model.fit()
            return results
        except Exception as e:
            logger.error(f"Erreur ARIMA: {e}")
            # Fallback avec ordre simplifié
            try:
                model = ARIMA(train_data, order=(1, 1, 0))
                return model.fit()
            except:
                return None
    
    @staticmethod
    def calculate_arima_order(ts_data: pd.Series) -> Tuple:
        """
        Détermine automatiquement l'ordre ARIMA (p, d, q)
        """
        try:
            from statsmodels.tsa.stattools import adfuller, acf, pacf
            
            # Test de stationnarité
            adf_result = adfuller(ts_data, autolag='AIC')
            p_value = adf_result[1]
            
            # d = 0 si stationnaire, 1 sinon
            d = 0 if p_value < 0.05 else 1
            
            # ACF et PACF pour p et q
            acf_vals = acf(ts_data, nlags=10)
            pacf_vals = pacf(ts_data, nlags=10)
            
            p = np.argmax(np.abs(pacf_vals[1:6])) + 1
            q = np.argmax(np.abs(acf_vals[1:6])) + 1
            
            return (p, d, q)
        except:
            return (1, 1, 1)  # Default
    
    @staticmethod
    def predict_next_period(model_results, steps: int = 5) -> Tuple[List[float], List[float]]:
        """
        Prédit les N prochaines valeurs
        Retourne (prédictions, intervalles_confiance)
        """
        try:
            forecast = model_results.get_forecast(steps=steps)
            predictions = forecast.predicted_mean.values
            conf_int = forecast.conf_int(alpha=0.05)
            
            return predictions, conf_int
        except Exception as e:
            logger.error(f"Erreur prédiction: {e}")
            return [], None
    
    @staticmethod
    def calculate_metrics(y_true: pd.Series, y_pred: np.ndarray) -> Dict:
        """
        Calcule les métriques de performance
        """
        # RMSE
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        
        # MAE
        mae = mean_absolute_error(y_true, y_pred)
        
        # MAPE
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        # Directional Accuracy (% de bonnes prédictions de direction)
        actual_direction = np.diff(y_true) > 0
        pred_direction = np.diff(y_pred) > 0
        directional_accuracy = np.mean(actual_direction == pred_direction) * 100
        
        return {
            'rmse': float(rmse),
            'mae': float(mae),
            'mape': float(mape),
            'directional_accuracy': float(directional_accuracy)
        }
    
    @staticmethod
    def forecast_future(ts_df: pd.DataFrame, 
                       symbol: str,
                       periods: int = 5) -> Dict:
        """
        Prédiction complète pour les 5 prochains jours ouvrables
        
        Returns:
            {
                'symbol': str,
                'predictions': List[Dict],  # jour, prix, confidence
                'metrics': Dict,
                'current_price': float,
                'confidence_level': str,
                'trend': str
            }
        """
        try:
            if ts_df.empty:
                return {'error': 'Données insuffisantes'}
            
            # Déterminer l'ordre ARIMA
            order = PredictionService.calculate_arima_order(ts_df['close'])
            logger.info(f"ARIMA order for {symbol}: {order}")
            
            # Train/Test split
            train_data, test_data = PredictionService.prepare_training_data(ts_df)
            
            # Entraîner le modèle
            model_results = PredictionService.fit_arima_model(train_data, order)
            if model_results is None:
                return {'error': 'Modèle non entraîné'}
            
            # Calculer les métriques sur l'ensemble test
            test_predictions = model_results.get_forecast(steps=len(test_data)).predicted_mean
            metrics = PredictionService.calculate_metrics(test_data.values, test_predictions.values)
            
            # Prédire les 5 prochains jours
            full_predictions, _ = PredictionService.predict_next_period(model_results, periods)
            
            if full_predictions is None or len(full_predictions) == 0:
                return {'error': 'Prédiction échouée'}
            
            # Déterminer les jours ouvrables futurs
            last_date = ts_df['date'].iloc[-1]
            future_dates = PredictionService.get_business_days_ahead(last_date, periods)
            
            # Construire les résultats
            current_price = float(ts_df['close'].iloc[-1])
            predictions = []
            
            for i, (date, price) in enumerate(zip(future_dates, full_predictions)):
                price_float = float(price)
                change_percent = ((price_float - current_price) / current_price) * 100
                confidence = 100 - (i * 10)  # Confiance décroissante
                
                predictions.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'day': date.strftime('%A'),
                    'price': price_float,
                    'change_percent': change_percent,
                    'confidence': max(60, confidence)
                })
            
            # Détermine le trend global
            trend_change = ((full_predictions[-1] - current_price) / current_price) * 100
            trend = 'HAUSSE' if trend_change > 2 else 'BAISSE' if trend_change < -2 else 'STABLE'
            
            # Détermine le niveau de confiance global
            avg_mape = metrics['mape']
            if avg_mape < 5:
                confidence_level = 'TRÈS ÉLEVÉE'
            elif avg_mape < 15:
                confidence_level = 'ÉLEVÉE'
            elif avg_mape < 25:
                confidence_level = 'MOYENNE'
            else:
                confidence_level = 'FAIBLE'
            
            return {
                'symbol': symbol,
                'current_price': current_price,
                'predictions': predictions,
                'metrics': metrics,
                'trend': trend,
                'confidence_level': confidence_level,
                'period': f'5 prochains jours ouvrables',
                'model': 'ARIMA' + str(order),
                'data_points_used': len(train_data)
            }
            
        except Exception as e:
            logger.error(f"Erreur forecast: {e}")
            return {'error': str(e)}
    
    @staticmethod
    def get_business_days_ahead(start_date: datetime, days: int = 5) -> List[datetime]:
        """Calcule les N prochains jours ouvrables"""
        dates = []
        current = start_date + timedelta(days=1)
        
        while len(dates) < days:
            if current.weekday() < 5:  # 0-4 = lundi-vendredi
                dates.append(current)
            current += timedelta(days=1)
        
        return dates
    
    @staticmethod
    def generate_entry_exit_signals(predictions: List[Dict], 
                                   liquidity_metrics: Dict) -> Dict:
        """
        Génère les signaux d'entrée/sortie basés sur:
        - Trend de prix
        - Liquidité
        - Volatilité
        """
        if not predictions:
            return {}
        
        prices = [p['price'] for p in predictions]
        current_price = predictions[0]['price']
        future_price = predictions[-1]['price']
        
        price_change = ((future_price - current_price) / current_price) * 100
        
        signals = {
            'best_entry': None,
            'best_exit': None,
            'recommendation': None,
            'rationale': []
        }
        
        high_liquidity_prob = liquidity_metrics.get('high_liquidity_prob', 0)
        
        # Signaux
        if price_change > 3 and high_liquidity_prob > 0.3:
            signals['recommendation'] = 'BUY'
            signals['best_entry'] = predictions[0]['date']  # ASAP
            signals['best_exit'] = predictions[-1]['date']
            signals['rationale'] = [
                f"Hausse attendue: +{price_change:.2f}%",
                f"Liquidité élevée probable: {high_liquidity_prob*100:.1f}%"
            ]
        elif price_change < -3:
            signals['recommendation'] = 'SELL'
            signals['rationale'] = [f"Baisse attendue: {price_change:.2f}%"]
        else:
            signals['recommendation'] = 'HOLD'
            signals['rationale'] = ["Trend peu clair, attendre clarification"]
        
        return signals


prediction_service = PredictionService()

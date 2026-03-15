"""
Price Forecasting Service with Machine Learning
Prévision des prix en utilisant ARIMA, Prophet et LSTM
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error

logger = logging.getLogger(__name__)

try:
    from statsmodels.tsa.arima.model import ARIMA
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False
    logger.warning("statsmodels non disponible. ARIMA non disponible.")

try:
    import tensorflow as tf
    from tensorflow import keras
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logger.warning("TensorFlow non disponible. LSTM non disponible.")


class PriceForecastingService:
    """Service de prévision des prix avec ML"""
    
    def __init__(self):
        """Initialiser le service de prévision"""
        self.models_cache = {}
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.lookback_period = 30  # Utiliser les 30 derniers jours
    
    def forecast_arima(
        self,
        symbol: str,
        prices: List[float],
        periods: int = 5,
        order: Tuple = (1, 1, 1)
    ) -> Dict:
        """
        Prévision avec modèle ARIMA
        
        Args:
            symbol: Code du titre
            prices: Liste chronologique des prix
            periods: Nombre de période à prévoir
            order: Tuple (p, d, q) pour ARIMA
            
        Returns:
            Dict avec prévisions
        """
        result = {
            "symbol": symbol,
            "method": "ARIMA",
            "timestamp": datetime.now().isoformat(),
            "forecast_periods": periods,
            "predictions": [],
            "confidence_interval": [],
            "model_quality": {},
            "success": False
        }
        
        if not STATSMODELS_AVAILABLE or len(prices) < 20:
            result["error"] = "Données insuffisantes ou statsmodels non disponible"
            return result
        
        try:
            prices_array = np.array(prices[-self.lookback_period:])
            
            # Fit ARIMA model
            model = ARIMA(prices_array, order=order)
            fitted_model = model.fit()
            
            # Faire les prévisions
            forecast = fitted_model.get_forecast(steps=periods)
            forecast_values = forecast.predicted_mean.values
            confidence_intervals = forecast.conf_int(alpha=0.05).values
            
            # Calcul de la qualité du modèle
            residuals = fitted_model.resid
            mse = mean_squared_error(prices_array, fitted_model.fittedvalues)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(prices_array, fitted_model.fittedvalues)
            
            # Normaliser RMSE par rapport au prix moyen
            price_mean = np.mean(prices_array)
            mape = (rmse / price_mean) * 100 if price_mean != 0 else 0
            
            result["predictions"] = forecast_values.tolist()
            result["confidence_interval"] = confidence_intervals.tolist()
            result["model_quality"] = {
                "rmse": round(rmse, 4),
                "mape": round(mape, 2),
                "mae": round(mae, 4),
                "model_order": order
            }
            result["success"] = True
            
            logger.info(f"ARIMA forecast for {symbol}: MAPE={mape:.2f}%")
            
        except Exception as e:
            result["error"] = f"ARIMA fitting failed: {str(e)}"
            logger.error(f"ARIMA error for {symbol}: {str(e)}")
        
        return result
    
    def forecast_exponential_smoothing(
        self,
        symbol: str,
        prices: List[float],
        periods: int = 5
    ) -> Dict:
        """
        Prévision avec lissage exponentiel simple
        Alternative légère à ARIMA
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            periods: Nombre de périodes à prévoir
            
        Returns:
            Dict avec prévisions
        """
        result = {
            "symbol": symbol,
            "method": "EXPONENTIAL_SMOOTHING",
            "timestamp": datetime.now().isoformat(),
            "forecast_periods": periods,
            "predictions": [],
            "success": False
        }
        
        if len(prices) < 10:
            result["error"] = "Données insuffisantes"
            return result
        
        try:
            prices_array = np.array(prices[-self.lookback_period:])
            
            # Paramètres de lissage
            alpha = 0.3  # Poids pour les données récentes
            
            # Calcul du lissage exponentiel
            forecast_values = []
            ema = prices_array[0]
            
            for price in prices_array[1:]:
                ema = alpha * price + (1 - alpha) * ema
            
            # Prévisions futures
            current_forecast = ema
            for i in range(periods):
                forecast_values.append(current_forecast)
                # Légère décayance pour les prévisions futures
                current_forecast = current_forecast * (1 - 0.01 * (i + 1))
            
            # Calculer l'erreur
            mape = self._calculate_mape(prices_array, ema)
            
            result["predictions"] = forecast_values
            result["model_quality"] = {"mape": round(mape, 2)}
            result["success"] = True
            
        except Exception as e:
            result["error"] = f"Exponential smoothing failed: {str(e)}"
            logger.error(f"Exponential smoothing error for {symbol}: {str(e)}")
        
        return result
    
    def forecast_lstm(
        self,
        symbol: str,
        prices: List[float],
        periods: int = 5,
        lookback: int = 30
    ) -> Dict:
        """
        Prévision avec modèle LSTM (réseau de neurones)
        Prévisions plus avancées mais nécessite plus de données
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            periods: Nombre de périodes à prévoir
            lookback: Fenêtre de lookback
            
        Returns:
            Dict avec prévisions
        """
        result = {
            "symbol": symbol,
            "method": "LSTM",
            "timestamp": datetime.now().isoformat(),
            "forecast_periods": periods,
            "predictions": [],
            "success": False
        }
        
        if not TENSORFLOW_AVAILABLE or len(prices) < 50:
            result["error"] = "TensorFlow non disponible ou données insuffisantes (min 50 points)"
            return result
        
        try:
            prices_array = np.array(prices[-self.lookback_period:]).reshape(-1, 1)
            
            # Normalisation
            scaled_prices = self.scaler.fit_transform(prices_array)
            
            # Créer les séquences pour LSTM
            X, y = self._create_sequences(scaled_prices, lookback)
            
            if len(X) < 5:
                result["error"] = "Pas assez de séquences créées"
                return result
            
            # Construire le modèle LSTM
            model = keras.Sequential([
                keras.layers.LSTM(50, activation='relu', input_shape=(lookback, 1)),
                keras.layers.Dense(25),
                keras.layers.Dense(1)
            ])
            model.compile(optimizer='adam', loss='mse')
            
            # Entraîner silencieusement
            model.fit(X, y, epochs=10, batch_size=8, verbose=0)
            
            # Prévisions
            last_sequence = scaled_prices[-lookback:].reshape(1, lookback, 1)
            forecast_scaled = []
            
            current_sequence = last_sequence.copy()
            for _ in range(periods):
                next_pred = model.predict(current_sequence, verbose=0)
                forecast_scaled.append(next_pred[0, 0])
                
                # Préparer la séquence suivante
                new_sequence = np.append(current_sequence[0, 1:, 0], next_pred[0, 0])
                current_sequence = new_sequence.reshape(1, lookback, 1)
            
            # Inverse scaling
            forecast_scaled = np.array(forecast_scaled).reshape(-1, 1)
            forecast_values = self.scaler.inverse_transform(forecast_scaled).flatten().tolist()
            
            result["predictions"] = forecast_values
            result["success"] = True
            
        except Exception as e:
            result["error"] = f"LSTM forecasting failed: {str(e)}"
            logger.error(f"LSTM error for {symbol}: {str(e)}")
        
        return result
    
    def forecast_ensemble(
        self,
        symbol: str,
        prices: List[float],
        periods: int = 5,
        weights: Dict = None
    ) -> Dict:
        """
        Prévision ensemble combinant plusieurs modèles
        Combine ARIMA, Exponential Smoothing et LSTM avec poids
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            periods: Nombre de périodes
            weights: Poids pour chaque modèle
            
        Returns:
            Dict avec prévisions ensemble
        """
        if weights is None:
            weights = {
                "arima": 0.4,
                "exponential_smoothing": 0.35,
                "lstm": 0.25
            }
        
        result = {
            "symbol": symbol,
            "method": "ENSEMBLE",
            "timestamp": datetime.now().isoformat(),
            "forecast_periods": periods,
            "predictions": [],
            "component_forecasts": {},
            "success": False
        }
        
        # Recueillir les prévisions de chaque modèle
        forecasts = {}
        
        # ARIMA
        arima_result = self.forecast_arima(symbol, prices, periods)
        if arima_result.get("success"):
            forecasts["arima"] = arima_result["predictions"]
            result["component_forecasts"]["arima"] = arima_result
        
        # Exponential Smoothing
        es_result = self.forecast_exponential_smoothing(symbol, prices, periods)
        if es_result.get("success"):
            forecasts["exponential_smoothing"] = es_result["predictions"]
            result["component_forecasts"]["exponential_smoothing"] = es_result
        
        # LSTM (si disponible)
        lstm_result = self.forecast_lstm(symbol, prices, periods)
        if lstm_result.get("success"):
            forecasts["lstm"] = lstm_result["predictions"]
            result["component_forecasts"]["lstm"] = lstm_result
        
        # Calculer les prévisions pondérées
        if forecasts:
            ensemble_forecast = np.zeros(periods)
            total_weight = 0
            
            for method, predictions in forecasts.items():
                weight = weights.get(method, 0)
                if weight > 0:
                    ensemble_forecast += np.array(predictions) * weight
                    total_weight += weight
            
            if total_weight > 0:
                ensemble_forecast = ensemble_forecast / total_weight
                result["predictions"] = ensemble_forecast.tolist()
                result["success"] = True
        
        return result
    
    def get_price_prediction_confidence(
        self,
        symbol: str,
        forecast: Dict,
        current_price: float
    ) -> Dict:
        """
        Analyser la confiance dans la prévision
        
        Args:
            symbol: Code du titre
            forecast: Résultat de prévision
            current_price: Prix actuel
            
        Returns:
            Dict avec niveau de confiance
        """
        confidence = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "method": forecast.get("method"),
            "confidence_level": "LOW",
            "confidence_score": 0.0,
            "factors": {}
        }
        
        # Facteur 1: Qualité du modèle (MAPE)
        mape = forecast.get("model_quality", {}).get("mape", 50)
        mape_factor = max(0, 1 - (mape / 100))
        confidence["factors"]["mape"] = round(mape_factor, 2)
        
        # Facteur 2: Stabilité des prévisions
        predictions = forecast.get("predictions", [])
        if len(predictions) > 1:
            prediction_std = np.std(predictions)
            prediction_mean = np.mean(predictions)
            stability = 1 - (prediction_std / (prediction_mean + 0.001))
            confidence["factors"]["stability"] = round(max(0, stability), 2)
        
        # Facteur 3: Prévisions réalistes
        if predictions:
            avg_forecast = np.mean(predictions)
            price_change = abs(avg_forecast - current_price) / current_price
            realism = 1 - min(1, price_change / 0.2)  # Max 20% de changement
            confidence["factors"]["realism"] = round(max(0, realism), 2)
        
        # Score global
        factors_list = list(confidence["factors"].values())
        if factors_list:
            confidence["confidence_score"] = round(np.mean(factors_list), 2)
            
            if confidence["confidence_score"] > 0.7:
                confidence["confidence_level"] = "HIGH"
            elif confidence["confidence_score"] > 0.5:
                confidence["confidence_level"] = "MEDIUM"
            else:
                confidence["confidence_level"] = "LOW"
        
        return confidence
    
    def _create_sequences(self, data: np.ndarray, lookback: int) -> Tuple:
        """Créer des séquences pour LSTM"""
        X, y = [], []
        for i in range(len(data) - lookback - 1):
            X.append(data[i:(i + lookback), 0])
            y.append(data[i + lookback, 0])
        return np.array(X).reshape(-1, lookback, 1), np.array(y).reshape(-1, 1)
    
    def _calculate_mape(self, actual: np.ndarray, predicted: np.ndarray) -> float:
        """Calculer MAPE (Mean Absolute Percentage Error)"""
        return np.mean(np.abs((actual - predicted) / actual)) * 100
    
    def forecast_all_methods(
        self,
        symbol: str,
        prices: List[float],
        periods: int = 5
    ) -> Dict:
        """
        Générer des prévisions avec tous les modèles disponibles
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            periods: Nombre de périodes
            
        Returns:
            Dict avec toutes les prévisions
        """
        result = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "forecast_periods": periods,
            "current_price": prices[-1] if prices else None,
            "forecasts": {}
        }
        
        # Ensemble (combinaison optimale)
        ensemble_result = self.forecast_ensemble(symbol, prices, periods)
        result["forecasts"]["ensemble"] = ensemble_result
        result["primary_forecast"] = ensemble_result.get("predictions", [])
        
        # Autres modèles
        if STATSMODELS_AVAILABLE:
            result["forecasts"]["arima"] = self.forecast_arima(symbol, prices, periods)
        
        result["forecasts"]["exponential_smoothing"] = self.forecast_exponential_smoothing(
            symbol, prices, periods
        )
        
        if TENSORFLOW_AVAILABLE:
            result["forecasts"]["lstm"] = self.forecast_lstm(symbol, prices, periods)
        
        # Confiance dans la prévision principale
        if result["primary_forecast"]:
            result["confidence"] = self.get_price_prediction_confidence(
                symbol, ensemble_result, prices[-1]
            )
        
        return result


# Instance globale
price_forecasting_service = PriceForecastingService()

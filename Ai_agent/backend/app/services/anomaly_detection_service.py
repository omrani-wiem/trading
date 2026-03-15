"""
Anomaly Detection Service
Détecte les anomalies de prix, volume et patterns de marché en temps réel
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from sklearn.ensemble import IsolationForest
from scipy import stats
import logging

logger = logging.getLogger(__name__)


class AnomalyDetectionService:
    """Service de détection d'anomalies pour les données de marché"""
    
    # Paramètres de détection
    PRICE_ZSCORE_THRESHOLD = 3.0  # Écarts-types pour anomalies de prix
    VOLUME_ZSCORE_THRESHOLD = 2.5  # Écarts-types pour anomalies de volume
    VOLATILITY_THRESHOLD = 0.05  # 5% de volatilité anormale
    MIN_HISTORY_POINTS = 20  # Points minimum pour analyse statistique
    
    def __init__(self):
        """Initialiser le service de détection d'anomalies"""
        self.anomaly_history = {}  # Stocker l'historique des anomalies
        self.isolation_forest = IsolationForest(
            contamination=0.1,  # Attendre 10% d'anomalies
            random_state=42,
            n_estimators=100
        )
    
    def detect_price_anomalies(
        self, 
        prices: List[float], 
        symbol: str,
        lookback: int = 20
    ) -> Dict:
        """
        Détecter les anomalies de prix avec Z-score et tendances
        
        Args:
            prices: Liste des prix récents
            symbol: Code du titre
            lookback: Nombre de périodes à considérer
            
        Returns:
            Dict avec anomalies détectées
        """
        if len(prices) < self.MIN_HISTORY_POINTS:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Données insuffisantes",
                "severity": "NONE"
            }
        
        prices_array = np.array(prices[-lookback:])
        current_price = prices_array[-1]
        previous_price = prices_array[-2]
        
        # Calculer les statistiques
        mean_price = np.mean(prices_array)
        std_price = np.std(prices_array)
        
        if std_price == 0:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Pas de variation de prix",
                "severity": "NONE"
            }
        
        # Z-score de prix
        zscore = abs((current_price - mean_price) / std_price)
        alert = zscore > self.PRICE_ZSCORE_THRESHOLD
        
        # Changement de prix en %
        price_change_pct = abs((current_price - previous_price) / previous_price) * 100
        
        # Détecteur Gap/Jump
        gap_detected = price_change_pct > 5.0  # Gap > 5%
        
        anomalies = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "anomalies_detected": alert or gap_detected,
            "price_anomalies": {
                "zscore": round(zscore, 3),
                "is_anomaly": alert,
                "severity": self._classify_severity_price(zscore),
                "current_price": round(current_price, 4),
                "mean_price": round(mean_price, 4),
                "std_dev": round(std_price, 4)
            },
            "gap_detection": {
                "gap_detected": gap_detected,
                "change_pct": round(price_change_pct, 2),
                "severity": "HIGH" if gap_detected else "NONE"
            }
        }
        
        return anomalies
    
    def detect_volume_anomalies(
        self,
        volumes: List[float],
        symbol: str,
        lookback: int = 20
    ) -> Dict:
        """
        Détecter les anomalies de volume
        
        Args:
            volumes: Liste des volumes
            symbol: Code du titre
            lookback: Nombre de périodes à considérer
            
        Returns:
            Dict avec anomalies de volume
        """
        if len(volumes) < self.MIN_HISTORY_POINTS:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Données insuffisantes"
            }
        
        volumes_array = np.array(volumes[-lookback:])
        current_volume = volumes_array[-1]
        
        # Calculer les statistiques
        mean_volume = np.mean(volumes_array[:-1])  # Exclure le dernier
        std_volume = np.std(volumes_array[:-1])
        avg_volume_sma = np.mean(volumes_array[-5:-1])  # SMA 5 périodes
        
        if std_volume == 0 or mean_volume == 0:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Volume constant ou zéro"
            }
        
        # Z-score du volume
        zscore = (current_volume - mean_volume) / std_volume
        
        # Ratio par rapport à la moyenne
        volume_ratio = current_volume / avg_volume_sma if avg_volume_sma > 0 else 0
        
        # Seuil d'anomalie : volume > 2x la moyenne
        is_spike = volume_ratio > 2.0
        is_outlier = zscore > self.VOLUME_ZSCORE_THRESHOLD
        
        anomalies = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "anomalies_detected": is_spike or is_outlier,
            "volume_anomalies": {
                "current_volume": int(current_volume),
                "average_volume": int(mean_volume),
                "volume_ratio": round(volume_ratio, 2),
                "zscore": round(zscore, 3),
                "spike_detected": is_spike,
                "outlier_detected": is_outlier,
                "severity": self._classify_severity_volume(volume_ratio, zscore)
            }
        }
        
        return anomalies
    
    def detect_volatility_anomalies(
        self,
        prices: List[float],
        symbol: str,
        lookback: int = 20
    ) -> Dict:
        """
        Détecter les anomalies de volatilité
        
        Args:
            prices: Liste des prix
            symbol: Code du titre
            lookback: Nombre de périodes à considérer
            
        Returns:
            Dict avec anomalies de volatilité
        """
        if len(prices) < self.MIN_HISTORY_POINTS + 5:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Données insuffisantes"
            }
        
        prices_array = np.array(prices[-lookback:])
        
        # Calculer les rendements
        returns = np.diff(prices_array) / prices_array[:-1]
        current_volatility = np.std(returns[-5:])  # Vol sur 5 dernières périodes
        historical_volatility = np.std(returns)  # Vol historique
        
        if historical_volatility == 0:
            return {
                "symbol": symbol,
                "anomalies_detected": False,
                "reason": "Volatilité historique zéro"
            }
        
        # Ratio de volatilité
        vol_ratio = current_volatility / historical_volatility
        is_anomaly = vol_ratio > (1 + self.VOLATILITY_THRESHOLD)
        
        anomalies = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "anomalies_detected": is_anomaly,
            "volatility_anomalies": {
                "current_volatility": round(current_volatility * 100, 2),
                "historical_volatility": round(historical_volatility * 100, 2),
                "volatility_ratio": round(vol_ratio, 3),
                "is_elevated": is_anomaly,
                "severity": "HIGH" if vol_ratio > 1.5 else ("MEDIUM" if is_anomaly else "NONE")
            }
        }
        
        return anomalies
    
    def detect_pattern_anomalies(
        self,
        prices: List[float],
        volumes: List[float],
        symbol: str
    ) -> Dict:
        """
        Détecter les patterns anormaux (reversal, divergences, etc.)
        
        Args:
            prices: Liste des prix
            volumes: Liste des volumes
            symbol: Code du titre
            
        Returns:
            Dict avec patterns détectés
        """
        if len(prices) < 10 or len(volumes) < 10:
            return {"symbol": symbol, "anomalies_detected": False}
        
        prices_array = np.array(prices[-10:])
        volumes_array = np.array(volumes[-10:])
        
        patterns = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "patterns": [],
            "anomalies_detected": False
        }
        
        # Pattern 1: Prix bas mais volume haut (accumulation)
        if prices_array[-1] < np.mean(prices_array[:-1]):
            if volumes_array[-1] > np.mean(volumes_array[:-1]) * 1.5:
                patterns["patterns"].append({
                    "type": "ACCUMULATION",
                    "description": "Prix bas avec volume élevé - Accumulation détectée",
                    "severity": "MEDIUM"
                })
                patterns["anomalies_detected"] = True
        
        # Pattern 2: Prix haut mais volume bas (distribution)
        if prices_array[-1] > np.mean(prices_array[:-1]):
            if volumes_array[-1] < np.mean(volumes_array[:-1]) * 0.7:
                patterns["patterns"].append({
                    "type": "DISTRIBUTION",
                    "description": "Prix haut avec volume faible - Distribution détectée",
                    "severity": "MEDIUM"
                })
                patterns["anomalies_detected"] = True
        
        # Pattern 3: Divergence prix-volume (prix monte mais volume baisse)
        price_trend = "UP" if prices_array[-1] > prices_array[-2] else "DOWN"
        volume_trend = "UP" if volumes_array[-1] > np.mean(volumes_array[-3:-1]) else "DOWN"
        
        if price_trend == "UP" and volume_trend == "DOWN":
            patterns["patterns"].append({
                "type": "DIVERGENCE_PRICE_VOLUME",
                "description": "Prix monte mais volume baisse - Divergence haussière faible",
                "severity": "MEDIUM"
            })
            patterns["anomalies_detected"] = True
        
        return patterns
    
    def detect_market_microstructure_anomalies(
        self,
        bid: float,
        ask: float,
        last_price: float,
        volume: float,
        symbol: str
    ) -> Dict:
        """
        Détecter les anomalies de microstructure de marché
        
        Args:
            bid: Prix bid
            ask: Prix ask
            last_price: Dernier prix
            volume: Volume
            symbol: Code du titre
            
        Returns:
            Dict avec anomalies de microstructure
        """
        anomalies = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "anomalies_detected": False,
            "microstructure_issues": []
        }
        
        # Problème 1: Écart bid-ask excessif
        if bid > 0 and ask > bid:
            spread_pct = ((ask - bid) / bid) * 100
            if spread_pct > 2.0:  # Seuil 2%
                anomalies["microstructure_issues"].append({
                    "type": "EXCESSIVE_SPREAD",
                    "spread_pct": round(spread_pct, 3),
                    "severity": "HIGH" if spread_pct > 5 else "MEDIUM"
                })
                anomalies["anomalies_detected"] = True
        
        # Problème 2: Prix hors spread bid-ask
        if not (bid <= last_price <= ask):
            anomalies["microstructure_issues"].append({
                "type": "PRICE_OUT_OF_SPREAD",
                "description": "Dernier prix en dehors de l'écart bid-ask",
                "severity": "HIGH"
            })
            anomalies["anomalies_detected"] = True
        
        return anomalies
    
    def _classify_severity_price(self, zscore: float) -> str:
        """Classifier la sévérité d'une anomalie de prix"""
        if zscore > 5.0:
            return "CRITICAL"
        elif zscore > 3.0:
            return "HIGH"
        elif zscore > 2.0:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _classify_severity_volume(self, ratio: float, zscore: float) -> str:
        """Classifier la sévérité d'une anomalie de volume"""
        if ratio > 5.0 or zscore > 3.0:
            return "CRITICAL"
        elif ratio > 3.0 or zscore > 2.5:
            return "HIGH"
        elif ratio > 2.0 or zscore > 2.0:
            return "MEDIUM"
        else:
            return "LOW"
    
    def detect_all_anomalies(
        self,
        symbol: str,
        prices: List[float],
        volumes: List[float],
        bid: float = None,
        ask: float = None,
        last_price: float = None
    ) -> Dict:
        """
        Détecter tous les types d'anomalies pour un titre
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            volumes: Liste des volumes
            bid: Prix bid
            ask: Prix ask
            last_price: Dernier prix
            
        Returns:
            Dict avec toutes les anomalies détectées
        """
        result = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "overall_anomaly_level": "NONE",
            "anomalies": []
        }
        
        # Anomalies de prix
        price_anomalies = self.detect_price_anomalies(prices, symbol)
        if price_anomalies.get("anomalies_detected"):
            result["anomalies"].append(price_anomalies)
        
        # Anomalies de volume
        volume_anomalies = self.detect_volume_anomalies(volumes, symbol)
        if volume_anomalies.get("anomalies_detected"):
            result["anomalies"].append(volume_anomalies)
        
        # Anomalies de volatilité
        volatility_anomalies = self.detect_volatility_anomalies(prices, symbol)
        if volatility_anomalies.get("anomalies_detected"):
            result["anomalies"].append(volatility_anomalies)
        
        # Patterns
        patterns = self.detect_pattern_anomalies(prices, volumes, symbol)
        if patterns.get("anomalies_detected"):
            result["anomalies"].append(patterns)
        
        # Microstructure
        if bid and ask and last_price:
            microstructure = self.detect_market_microstructure_anomalies(
                bid, ask, last_price, volumes[-1] if volumes else 0, symbol
            )
            if microstructure.get("anomalies_detected"):
                result["anomalies"].append(microstructure)
        
        # Déterminer le niveau global
        if result["anomalies"]:
            severity_levels = []
            for anomaly in result["anomalies"]:
                if "severity" in anomaly.get("price_anomalies", {}):
                    severity_levels.append(anomaly["price_anomalies"]["severity"])
                if "severity" in anomaly.get("volume_anomalies", {}):
                    severity_levels.append(anomaly["volume_anomalies"]["severity"])
                if "patterns" in anomaly:
                    for pattern in anomaly["patterns"]:
                        severity_levels.append(pattern.get("severity", "LOW"))
            
            # Classification globale
            if "CRITICAL" in severity_levels:
                result["overall_anomaly_level"] = "CRITICAL"
            elif "HIGH" in severity_levels:
                result["overall_anomaly_level"] = "HIGH"
            elif "MEDIUM" in severity_levels:
                result["overall_anomaly_level"] = "MEDIUM"
            else:
                result["overall_anomaly_level"] = "LOW"
        
        return result


# Instance globale
anomaly_service = AnomalyDetectionService()

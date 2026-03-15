"""
Suspicious Behavior Detection Service
Détecte les comportements suspects en quasi temps réel (manipulation, front-running, etc.)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SuspiciousBehaviorType(Enum):
    """Types de comportements suspects détectés"""
    PUMP_AND_DUMP = "pump_and_dump"
    WASH_TRADING = "wash_trading"
    SPOOFING = "spoofing"
    LAYERING = "layering"
    FRONT_RUNNING = "front_running"
    UNUSUAL_PRICE_MOVEMENT = "unusual_price_movement"
    MARKET_MANIPULATION = "market_manipulation"
    VOLUME_SPIKE_MANIPULATION = "volume_spike_manipulation"
    NAKED_SHORT_SELLING = "naked_short_selling"
    INSIDER_TRADING_SIGNAL = "insider_trading_signal"


class SuspiciousBehaviorDetectionService:
    """Service de détection des comportements suspects sur le marché"""
    
    # Seuils de détection
    PUMP_AND_DUMP_THRESHOLD = 0.20  # 20% de hausse en court terme
    PRICE_JUMP_THRESHOLD = 0.10  # 10% de saut
    VOLUME_SPIKE_MULTIPLIER = 3.0  # Volume > 3x la moyenne
    LAYERING_ORDERS_MIN = 5  # Minimum d'ordres pour layering
    WASH_TRADING_VOLUME_RATIO = 0.95  # Ratio achat/vente très proche de 1.0
    
    def __init__(self):
        """Initialiser le service de détection de comportements suspects"""
        self.behavior_history = {}
        self.order_book_history = {}
    
    def detect_pump_and_dump(
        self,
        symbol: str,
        prices: List[float],
        volumes: List[float],
        time_window_hours: int = 24
    ) -> Dict:
        """
        Détecter le pattern Pump and Dump
        Hausse rapide following d'une baisse brutale
        
        Args:
            symbol: Code du titre
            prices: Liste des prix (chronologique)
            volumes: Liste des volumes
            time_window_hours: Fenêtre temporelle d'analyse
            
        Returns:
            Dict avec résultats de détection
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.PUMP_AND_DUMP.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0,
            "details": []
        }
        
        if len(prices) < 10 or len(volumes) < 10:
            return result
        
        prices_array = np.array(prices[-20:])  # Dernières 20 périodes
        volumes_array = np.array(volumes[-20:])
        
        # Phase PUMP: hausse rapide
        price_change = (prices_array[-1] - prices_array[-10]) / prices_array[-10]
        
        if price_change > self.PUMP_AND_DUMP_THRESHOLD:
            # Vérifier le volume
            pump_volume = np.mean(volumes_array[-10:]) / np.mean(volumes_array[-20:-10])
            
            # Vérifier la volatilité
            returns = np.diff(prices_array) / prices_array[:-1]
            volatility = np.std(returns[-10:])
            
            if pump_volume > 1.5 and volatility > 0.02:
                result["detected"] = True
                result["confidence"] = min(0.95, 0.4 + (price_change / 0.5) * 0.5)
                result["details"].append({
                    "phase": "PUMP_DETECTED",
                    "price_increase": f"{price_change*100:.2f}%",
                    "volume_increase": f"{(pump_volume-1)*100:.2f}%",
                    "volatility": f"{volatility*100:.2f}%",
                    "risk_level": "CRITICAL"
                })
        
        return result
    
    def detect_wash_trading(
        self,
        symbol: str,
        buy_orders: List[Dict],
        sell_orders: List[Dict],
        time_window_minutes: int = 60
    ) -> Dict:
        """
        Détecter le Wash Trading
        Achats et ventes du même trader au même prix/volume
        
        Args:
            symbol: Code du titre
            buy_orders: Liste des ordres d'achat
            sell_orders: Liste des ordres de vente
            time_window_minutes: Fenêtre temporelle d'analyse
            
        Returns:
            Dict avec résultats de détection
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.WASH_TRADING.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0,
            "suspicious_pairs": []
        }
        
        if not buy_orders or not sell_orders:
            return result
        
        # Calculer le ratio achat/vente total
        total_buy_volume = sum(order.get("volume", 0) for order in buy_orders)
        total_sell_volume = sum(order.get("volume", 0) for order in sell_orders)
        
        if total_buy_volume == 0 or total_sell_volume == 0:
            return result
        
        volume_ratio = min(total_buy_volume, total_sell_volume) / max(total_buy_volume, total_sell_volume)
        
        # Vérifier si le ratio est anormalement proche de 1.0
        if volume_ratio > self.WASH_TRADING_VOLUME_RATIO:
            result["detected"] = True
            result["confidence"] = 0.7
            result["suspicious_pairs"].append({
                "pattern": "MATCHED_BUY_SELL_VOLUMES",
                "buy_volume": total_buy_volume,
                "sell_volume": total_sell_volume,
                "ratio": round(volume_ratio, 3),
                "description": "Volumes d'achat et vente anormalement équilibrés"
            })
        
        # Chercher les ordres appairés (même prix, même volume, peu de temps d'écart)
        for buy_order in buy_orders[-10:]:  # Derniers 10 ordres
            for sell_order in sell_orders[-10:]:
                if (abs(buy_order.get("price", 0) - sell_order.get("price", 0)) < 0.01 and
                    abs(buy_order.get("volume", 0) - sell_order.get("volume", 0)) < 0.01):
                    
                    time_diff = abs(
                        buy_order.get("timestamp", datetime.now()) - 
                        sell_order.get("timestamp", datetime.now())
                    ).total_seconds() / 60
                    
                    if time_diff < time_window_minutes:
                        result["detected"] = True
                        result["confidence"] = min(0.95, result["confidence"] + 0.15)
                        result["suspicious_pairs"].append({
                            "pattern": "IDENTICAL_ORDER_PAIR",
                            "price": buy_order.get("price"),
                            "volume": buy_order.get("volume"),
                            "time_diff_minutes": round(time_diff, 2),
                            "description": "Ordres achat/vente identiques détectés"
                        })
        
        return result
    
    def detect_spoofing(
        self,
        symbol: str,
        order_book_snapshots: List[Dict],
        time_window_seconds: int = 60
    ) -> Dict:
        """
        Détecter le Spoofing
        Ordres massifs rapidement annulés sans exécution
        
        Args:
            symbol: Code du titre
            order_book_snapshots: Snapshots de carnet de commandes
            time_window_seconds: Fenêtre temporelle d'analyse
            
        Returns:
            Dict avec résultats de détection
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.SPOOFING.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0,
            "large_orders_cancelled": []
        }
        
        if len(order_book_snapshots) < 2:
            return result
        
        current_snapshot = order_book_snapshots[-1]
        previous_snapshot = order_book_snapshots[-2]
        
        # Chercher les ordres apparaissant puis disparaissant
        current_bids = {str(order.get("price", 0)): order.get("volume", 0) 
                       for order in current_snapshot.get("bids", [])}
        current_asks = {str(order.get("price", 0)): order.get("volume", 0) 
                       for order in current_snapshot.get("asks", [])}
        
        previous_bids = {str(order.get("price", 0)): order.get("volume", 0) 
                        for order in previous_snapshot.get("bids", [])}
        previous_asks = {str(order.get("price", 0)): order.get("volume", 0) 
                        for order in previous_snapshot.get("asks", [])}
        
        # Chercher les ordres massifs disparus
        for price, volume in previous_bids.items():
            if price not in current_bids and volume > 1000:  # Seuil de volume
                result["large_orders_cancelled"].append({
                    "side": "BID",
                    "price": float(price),
                    "volume": volume,
                    "description": "Ordre BID massif annulé"
                })
                result["detected"] = True
        
        for price, volume in previous_asks.items():
            if price not in current_asks and volume > 1000:
                result["large_orders_cancelled"].append({
                    "side": "ASK",
                    "price": float(price),
                    "volume": volume,
                    "description": "Ordre ASK massif annulé"
                })
                result["detected"] = True
        
        if result["large_orders_cancelled"]:
            result["confidence"] = min(0.85, len(result["large_orders_cancelled"]) * 0.2)
        
        return result
    
    def detect_layering(
        self,
        symbol: str,
        order_book_history: List[Dict]
    ) -> Dict:
        """
        Détecter le Layering
        Plusieurs ordres au même prix avec volumes décroissants
        
        Args:
            symbol: Code du titre
            order_book_history: Historique du carnet
            
        Returns:
            Dict avec résultats de détection
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.LAYERING.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0,
            "layers_detected": []
        }
        
        if not order_book_history:
            return result
        
        latest_snapshot = order_book_history[-1] if isinstance(order_book_history[-1], dict) else {}
        
        # Analyser les BIDs
        bids = latest_snapshot.get("bids", [])
        if len(bids) >= self.LAYERING_ORDERS_MIN:
            bid_prices = sorted(set(order.get("price", 0) for order in bids), reverse=True)
            
            # Chercher des ordres avec volumes décroissants au même prix
            for i in range(len(bid_prices)-1):
                price = bid_prices[i]
                orders_at_price = [o for o in bids if o.get("price", 0) == price]
                
                if len(orders_at_price) > self.LAYERING_ORDERS_MIN:
                    volumes = [o.get("volume", 0) for o in orders_at_price]
                    if all(volumes[i] >= volumes[i+1] for i in range(len(volumes)-1)):
                        result["detected"] = True
                        result["layers_detected"].append({
                            "side": "BID",
                            "price": price,
                            "orders_count": len(orders_at_price),
                            "volumes": volumes,
                            "description": "Layering détecté en BID"
                        })
        
        # Analyser les ASKs
        asks = latest_snapshot.get("asks", [])
        if len(asks) >= self.LAYERING_ORDERS_MIN:
            ask_prices = sorted(set(order.get("price", 0) for order in asks))
            
            for i in range(len(ask_prices)-1):
                price = ask_prices[i]
                orders_at_price = [o for o in asks if o.get("price", 0) == price]
                
                if len(orders_at_price) > self.LAYERING_ORDERS_MIN:
                    volumes = [o.get("volume", 0) for o in orders_at_price]
                    if all(volumes[i] >= volumes[i+1] for i in range(len(volumes)-1)):
                        result["detected"] = True
                        result["layers_detected"].append({
                            "side": "ASK",
                            "price": price,
                            "orders_count": len(orders_at_price),
                            "volumes": volumes,
                            "description": "Layering détecté en ASK"
                        })
        
        if result["layers_detected"]:
            result["confidence"] = min(0.9, len(result["layers_detected"]) * 0.25)
        
        return result
    
    def detect_unusual_price_movement(
        self,
        symbol: str,
        price: float,
        previous_price: float,
        market_sentiment: float = 0.5
    ) -> Dict:
        """
        Détecter les mouvements de prix anormaux (gaps, déconnexions du marché)
        
        Args:
            symbol: Code du titre
            price: Prix actuel
            previous_price: Prix précédent
            market_sentiment: Sentiment du marché (-1 à 1)
            
        Returns:
            Dict avec résultats
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.UNUSUAL_PRICE_MOVEMENT.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0
        }
        
        if previous_price == 0:
            return result
        
        price_change = (price - previous_price) / previous_price
        
        # Déconnexion du sentiment : prix monte mais sentiment négatif
        if price_change > 0.05 and market_sentiment < -0.3:
            result["detected"] = True
            result["confidence"] = 0.7
            result["reason"] = "Prix en hausse mais sentiment négatif"
            result["details"] = {
                "price_change": f"{price_change*100:.2f}%",
                "market_sentiment": market_sentiment
            }
        
        # Saut important sans raison apparente
        elif abs(price_change) > self.PRICE_JUMP_THRESHOLD:
            result["detected"] = True
            result["confidence"] = 0.6
            result["reason"] = f"Mouvement de prix important : {abs(price_change)*100:.2f}%"
            result["details"] = {
                "price_change": f"{price_change*100:.2f}%",
                "severity": "HIGH" if abs(price_change) > 0.20 else "MEDIUM"
            }
        
        return result
    
    def detect_front_running_signals(
        self,
        symbol: str,
        large_order_size: float,
        pre_order_price_movement: float,
        pre_order_volume_spike: float
    ) -> Dict:
        """
        Détecter les signaux potentiels de Front-Running
        
        Args:
            symbol: Code du titre
            large_order_size: Taille d'un grand ordre
            pre_order_price_movement: Mouvement de prix avant l'ordre
            pre_order_volume_spike: Augmentation de volume avant l'ordre
            
        Returns:
            Dict avec résultats
        """
        result = {
            "symbol": symbol,
            "behavior_type": SuspiciousBehaviorType.FRONT_RUNNING.value,
            "detected": False,
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.0,
            "signals": []
        }
        
        # Signal 1: Volume spike avant grand ordre
        if pre_order_volume_spike > self.VOLUME_SPIKE_MULTIPLIER:
            result["signals"].append({
                "signal": "PRE_ORDER_VOLUME_SPIKE",
                "description": "Augmentation anormale du volume avant grand ordre",
                "multiplier": round(pre_order_volume_spike, 2)
            })
            result["detected"] = True
            result["confidence"] += 0.3
        
        # Signal 2: Mouvement de prix cohérent avec le grand ordre
        if abs(pre_order_price_movement) > 0.03:
            result["signals"].append({
                "signal": "PRE_ORDER_PRICE_MOVEMENT",
                "description": "Mouvement de prix avant ordre",
                "movement": f"{pre_order_price_movement*100:.2f}%"
            })
            result["detected"] = True
            result["confidence"] += 0.25
        
        return result
    
    def detect_all_suspicious_behaviors(
        self,
        symbol: str,
        prices: List[float],
        volumes: List[float],
        buy_orders: List[Dict] = None,
        sell_orders: List[Dict] = None,
        market_sentiment: float = 0.5
    ) -> Dict:
        """
        Détecter tous les comportements suspects
        
        Args:
            symbol: Code du titre
            prices: Liste des prix
            volumes: Liste des volumes
            buy_orders: Ordres d'achat (optionnel)
            sell_orders: Ordres de vente (optionnel)
            market_sentiment: Sentiment du marché
            
        Returns:
            Dict avec tous les comportements suspects détectés
        """
        result = {
            "symbol": symbol,
            "timestamp": datetime.now().isoformat(),
            "suspicious_behaviors": [],
            "overall_risk_level": "NONE",
            "alert_count": 0
        }
        
        # Pump and Dump
        pump_dump = self.detect_pump_and_dump(symbol, prices, volumes)
        if pump_dump.get("detected"):
            result["suspicious_behaviors"].append(pump_dump)
            result["alert_count"] += 1
        
        # Wash Trading
        if buy_orders and sell_orders:
            wash = self.detect_wash_trading(symbol, buy_orders, sell_orders)
            if wash.get("detected"):
                result["suspicious_behaviors"].append(wash)
                result["alert_count"] += 1
        
        # Mouvements de prix anormaux
        if len(prices) >= 2:
            unusual = self.detect_unusual_price_movement(
                symbol, prices[-1], prices[-2], market_sentiment
            )
            if unusual.get("detected"):
                result["suspicious_behaviors"].append(unusual)
                result["alert_count"] += 1
        
        # Déterminer le niveau de risque global
        if result["alert_count"] >= 3:
            result["overall_risk_level"] = "CRITICAL"
        elif result["alert_count"] == 2:
            result["overall_risk_level"] = "HIGH"
        elif result["alert_count"] == 1:
            result["overall_risk_level"] = "MEDIUM"
        
        return result


# Instance globale
suspicious_behavior_service = SuspiciousBehaviorDetectionService()

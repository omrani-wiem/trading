"""
Service d'alertes de prix et notifications
Surveille les prix et déclenche des alertes
"""

from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from typing import List, Dict, Optional
from datetime import datetime
from ..models.models import Base, User
from ..services.market_service import MarketDataService
import logging

logger = logging.getLogger(__name__)


class PriceAlert(Base):
    """Modèle pour les alertes de prix"""
    __tablename__ = "price_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    symbol = Column(String, nullable=False, index=True)
    condition = Column(String)  # "ABOVE", "BELOW", "CROSSES_UP", "CROSSES_DOWN"
    target_price = Column(Float, nullable=False)
    current_price = Column(Float)
    message = Column(String)
    is_active = Column(Boolean, default=True)
    triggered = Column(Boolean, default=False)
    triggered_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    expires_at = Column(DateTime, nullable=True)


class AlertService:
    """Service de gestion des alertes de prix"""
    
    @staticmethod
    def create_alert(
        db: Session,
        user: User,
        symbol: str,
        condition: str,
        target_price: float,
        message: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> PriceAlert:
        """Crée une nouvelle alerte de prix"""
        try:
            valid_conditions = ["ABOVE", "BELOW", "CROSSES_UP", "CROSSES_DOWN"]
            if condition not in valid_conditions:
                raise ValueError(f"Invalid condition. Must be one of: {valid_conditions}")
            
            if target_price <= 0:
                raise ValueError("Target price must be positive")
            
            # Message par défaut
            if not message:
                message = f"Alert: {symbol} {condition.lower().replace('_', ' ')} {target_price}"
            
            alert = PriceAlert(
                user_id=user.id,
                symbol=symbol.upper(),
                condition=condition,
                target_price=target_price,
                message=message,
                is_active=True,
                triggered=False,
                expires_at=expires_at
            )
            
            db.add(alert)
            db.commit()
            db.refresh(alert)
            
            logger.info(f"Alert created for user {user.id}: {symbol} {condition} {target_price}")
            return alert
            
        except Exception as e:
            logger.error(f"Error creating alert: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_user_alerts(
        db: Session,
        user: User,
        active_only: bool = True
    ) -> List[PriceAlert]:
        """Récupère les alertes d'un utilisateur"""
        query = db.query(PriceAlert).filter(PriceAlert.user_id == user.id)
        
        if active_only:
            query = query.filter(PriceAlert.is_active == True, PriceAlert.triggered == False)
        
        return query.order_by(PriceAlert.created_at.desc()).all()
    
    @staticmethod
    def delete_alert(db: Session, alert_id: int, user: User) -> bool:
        """Supprime une alerte"""
        try:
            alert = db.query(PriceAlert).filter(
                PriceAlert.id == alert_id,
                PriceAlert.user_id == user.id
            ).first()
            
            if not alert:
                raise ValueError("Alert not found")
            
            db.delete(alert)
            db.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error deleting alert: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def deactivate_alert(db: Session, alert_id: int, user: User) -> PriceAlert:
        """Désactive une alerte sans la supprimer"""
        try:
            alert = db.query(PriceAlert).filter(
                PriceAlert.id == alert_id,
                PriceAlert.user_id == user.id
            ).first()
            
            if not alert:
                raise ValueError("Alert not found")
            
            alert.is_active = False
            db.commit()
            db.refresh(alert)
            
            return alert
            
        except Exception as e:
            logger.error(f"Error deactivating alert: {e}")
            db.rollback()
            raise
    
    @staticmethod
    async def check_alerts(db: Session) -> List[Dict]:
        """Vérifie toutes les alertes actives et déclenche celles qui sont atteintes"""
        try:
            # Récupérer toutes les alertes actives
            alerts = db.query(PriceAlert).filter(
                PriceAlert.is_active == True,
                PriceAlert.triggered == False
            ).all()
            
            if not alerts:
                return []
            
            triggered_alerts = []
            
            # Grouper par symbole pour optimiser les appels API
            symbols_to_check = {}
            for alert in alerts:
                if alert.symbol not in symbols_to_check:
                    symbols_to_check[alert.symbol] = []
                symbols_to_check[alert.symbol].append(alert)
            
            # Vérifier chaque symbole
            for symbol, symbol_alerts in symbols_to_check.items():
                try:
                    # Récupérer le prix actuel
                    quote = await MarketDataService.get_quote(symbol)
                    current_price = quote.price
                    
                    # Vérifier chaque alerte pour ce symbole
                    for alert in symbol_alerts:
                        should_trigger = False
                        
                        # Vérifier la condition
                        if alert.condition == "ABOVE" and current_price > alert.target_price:
                            should_trigger = True
                        elif alert.condition == "BELOW" and current_price < alert.target_price:
                            should_trigger = True
                        elif alert.condition == "CROSSES_UP":
                            if alert.current_price and alert.current_price <= alert.target_price and current_price > alert.target_price:
                                should_trigger = True
                        elif alert.condition == "CROSSES_DOWN":
                            if alert.current_price and alert.current_price >= alert.target_price and current_price < alert.target_price:
                                should_trigger = True
                        
                        # Mettre à jour le prix actuel
                        alert.current_price = current_price
                        
                        # Déclencher l'alerte si nécessaire
                        if should_trigger:
                            alert.triggered = True
                            alert.triggered_at = datetime.now()
                            
                            triggered_alerts.append({
                                "alert_id": alert.id,
                                "user_id": alert.user_id,
                                "symbol": alert.symbol,
                                "condition": alert.condition,
                                "target_price": alert.target_price,
                                "current_price": current_price,
                                "message": alert.message,
                                "triggered_at": alert.triggered_at.isoformat()
                            })
                            
                            logger.info(f"Alert triggered: {alert.id} - {alert.message}")
                        
                        # Vérifier l'expiration
                        if alert.expires_at and datetime.now() > alert.expires_at:
                            alert.is_active = False
                            logger.info(f"Alert expired: {alert.id}")
                    
                except Exception as e:
                    logger.error(f"Error checking alerts for {symbol}: {e}")
                    continue
            
            db.commit()
            return triggered_alerts
            
        except Exception as e:
            logger.error(f"Error in check_alerts: {e}")
            db.rollback()
            return []
    
    @staticmethod
    def get_triggered_alerts(
        db: Session,
        user: User,
        limit: int = 50
    ) -> List[PriceAlert]:
        """Récupère l'historique des alertes déclenchées"""
        return db.query(PriceAlert).filter(
            PriceAlert.user_id == user.id,
            PriceAlert.triggered == True
        ).order_by(PriceAlert.triggered_at.desc()).limit(limit).all()


class WatchlistService:
    """Service de gestion des listes de surveillance"""
    
    @staticmethod
    def add_to_watchlist(
        db: Session,
        user: User,
        symbol: str,
        notes: Optional[str] = None
    ) -> Dict:
        """Ajoute un symbole à la watchlist"""
        # Pour l'instant, on utilise un champ JSON dans le modèle User
        # ou on peut créer une table dédiée
        
        # Version simplifiée : stockage en mémoire ou cache
        return {
            "user_id": user.id,
            "symbol": symbol.upper(),
            "notes": notes,
            "added_at": datetime.now().isoformat(),
            "message": f"{symbol} added to watchlist"
        }
    
    @staticmethod
    async def get_watchlist_quotes(
        db: Session,
        user: User,
        symbols: List[str]
    ) -> List[Dict]:
        """Récupère les cours de tous les symboles de la watchlist"""
        quotes = []
        
        for symbol in symbols:
            try:
                quote = await MarketDataService.get_quote(symbol)
                quotes.append({
                    "symbol": quote.symbol,
                    "price": quote.price,
                    "change": quote.change,
                    "change_percent": quote.change_percent,
                    "volume": quote.volume,
                    "timestamp": quote.timestamp.isoformat()
                })
            except Exception as e:
                logger.warning(f"Failed to get quote for {symbol}: {e}")
                quotes.append({
                    "symbol": symbol,
                    "error": str(e)
                })
        
        return quotes


class NotificationService:
    """Service de notifications (email, push, etc.)"""
    
    @staticmethod
    async def send_alert_notification(alert: Dict) -> bool:
        """Envoie une notification pour une alerte déclenchée"""
        try:
            # Ici, vous pouvez implémenter :
            # - Envoi d'email
            # - Notification push
            # - Webhook
            # - SMS
            
            logger.info(f"Notification sent for alert {alert['alert_id']}")
            
            # Pour l'instant, juste un log
            print(f"""
            ⚠️ ALERTE DE PRIX DÉCLENCHÉE ⚠️
            Symbole: {alert['symbol']}
            Condition: {alert['condition']}
            Prix cible: {alert['target_price']}
            Prix actuel: {alert['current_price']}
            Message: {alert['message']}
            """)
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    @staticmethod
    async def send_trade_confirmation(user_id: int, order_details: Dict) -> bool:
        """Envoie une confirmation de transaction"""
        try:
            logger.info(f"Trade confirmation sent to user {user_id}")
            
            print(f"""
            ✅ CONFIRMATION DE TRANSACTION
            Utilisateur: {user_id}
            Symbole: {order_details.get('symbol')}
            Type: {order_details.get('side')}
            Quantité: {order_details.get('quantity')}
            Prix: {order_details.get('price')}
            Status: {order_details.get('status')}
            """)
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending trade confirmation: {e}")
            return False

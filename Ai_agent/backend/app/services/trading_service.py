from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from ..models.models import Order, Position, Transaction, User, OrderStatus, OrderType, OrderSide, TransactionType
from ..models.schemas import OrderCreate, OrderResponse, PositionResponse, OrderSideEnum, OrderTypeEnum
import logging

logger = logging.getLogger(__name__)


class TradingService:
    """Service de trading avec gestion complète des ordres"""
    
    @staticmethod
    def create_order(db: Session, user: User, order_data: OrderCreate) -> Order:
        """Crée un nouvel ordre de trading"""
        
        # Validation du solde disponible
        estimated_cost = order_data.quantity * (order_data.price or 0)
        if order_data.side == OrderSideEnum.BUY:
            if user.available_balance < estimated_cost:
                raise ValueError("Solde insuffisant pour cette transaction")
        
        # Créer l'ordre
        order = Order(
            user_id=user.id,
            symbol=order_data.symbol,
            order_type=order_data.order_type.value,
            side=order_data.side.value,
            quantity=order_data.quantity,
            price=order_data.price,
            stop_price=order_data.stop_price,
            limit_price=order_data.limit_price,
            status=OrderStatus.PENDING.value,
            commission=estimated_cost * 0.001  # 0.1% commission
        )
        
        db.add(order)
        db.commit()
        db.refresh(order)
        
        # Pour les ordres market, exécution immédiate (simulation)
        if order_data.order_type == OrderTypeEnum.MARKET:
            TradingService._execute_order(db, order, user)
        
        return order
    
    @staticmethod
    def _execute_order(db: Session, order: Order, user: User):
        """Exécute un ordre (simulation)"""
        # Simuler le prix d'exécution
        execution_price = order.price or 100.0  # Prix simulé
        
        order.status = OrderStatus.FILLED.value
        order.filled_quantity = order.quantity
        order.average_fill_price = execution_price
        order.total_value = order.quantity * execution_price
        order.executed_at = datetime.utcnow()
        
        # Mise à jour du solde
        if order.side == OrderSide.BUY.value:
            user.available_balance -= (order.total_value + order.commission)
            
            # Créer ou mettre à jour la position
            position = db.query(Position).filter(
                Position.user_id == user.id,
                Position.symbol == order.symbol,
                Position.is_open == True
            ).first()
            
            if position:
                # Moyenne du prix d'entrée
                total_quantity = position.quantity + order.quantity
                position.entry_price = (
                    (position.entry_price * position.quantity + execution_price * order.quantity) 
                    / total_quantity
                )
                position.quantity = total_quantity
            else:
                # Nouvelle position
                position = Position(
                    user_id=user.id,
                    symbol=order.symbol,
                    side=order.side,
                    quantity=order.quantity,
                    entry_price=execution_price,
                    current_price=execution_price,
                    is_open=True
                )
                db.add(position)
        
        else:  # SELL
            user.available_balance += (order.total_value - order.commission)
            
            # Fermer ou réduire la position
            position = db.query(Position).filter(
                Position.user_id == user.id,
                Position.symbol == order.symbol,
                Position.is_open == True
            ).first()
            
            if position:
                if position.quantity <= order.quantity:
                    # Fermer complètement
                    position.is_open = False
                    position.closed_at = datetime.utcnow()
                    position.realized_pnl = (execution_price - position.entry_price) * position.quantity
                else:
                    # Réduire
                    position.quantity -= order.quantity
                    position.realized_pnl += (execution_price - position.entry_price) * order.quantity
        
        # Créer une transaction
        transaction = Transaction(
            user_id=user.id,
            transaction_type=TransactionType.TRADE.value,
            amount=-order.total_value if order.side == OrderSide.BUY.value else order.total_value,
            balance_after=user.available_balance,
            order_id=order.id,
            symbol=order.symbol,
            description=f"{order.side} {order.quantity} {order.symbol} @ {execution_price}"
        )
        db.add(transaction)
        
        db.commit()
        logger.info(f"Order {order.id} executed successfully")
    
    @staticmethod
    def get_user_orders(db: Session, user_id: int, status: Optional[str] = None) -> List[Order]:
        """Récupère les ordres d'un utilisateur"""
        query = db.query(Order).filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        return query.order_by(Order.created_at.desc()).all()
    
    @staticmethod
    def get_user_positions(db: Session, user_id: int, open_only: bool = True) -> List[Position]:
        """Récupère les positions d'un utilisateur"""
        query = db.query(Position).filter(Position.user_id == user_id)
        if open_only:
            query = query.filter(Position.is_open == True)
        return query.order_by(Position.opened_at.desc()).all()
    
    @staticmethod
    def update_position_prices(db: Session, symbol: str, current_price: float):
        """Met à jour les prix des positions pour un symbole"""
        positions = db.query(Position).filter(
            Position.symbol == symbol,
            Position.is_open == True
        ).all()
        
        for position in positions:
            position.current_price = current_price
            position.unrealized_pnl = (current_price - position.entry_price) * position.quantity
        
        db.commit()
    
    @staticmethod
    def close_position(db: Session, position_id: int, user_id: int) -> Position:
        """Ferme une position"""
        position = db.query(Position).filter(
            Position.id == position_id,
            Position.user_id == user_id,
            Position.is_open == True
        ).first()
        
        if not position:
            raise ValueError("Position not found or already closed")
        
        # Créer un ordre de vente
        order_data = OrderCreate(
            symbol=position.symbol,
            order_type=OrderTypeEnum.MARKET,
            side=OrderSideEnum.SELL if position.side == OrderSide.BUY.value else OrderSideEnum.BUY,
            quantity=position.quantity
        )
        
        user = db.query(User).filter(User.id == user_id).first()
        TradingService.create_order(db, user, order_data)
        
        return position
    
    @staticmethod
    def cancel_order(db: Session, order_id: int, user_id: int) -> Order:
        """Annule un ordre"""
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user_id
        ).first()
        
        if not order:
            raise ValueError("Order not found")
        
        if order.status in [OrderStatus.FILLED.value, OrderStatus.CANCELLED.value]:
            raise ValueError("Cannot cancel this order")
        
        order.status = OrderStatus.CANCELLED.value
        db.commit()
        
        return order


from ..models.schemas import OrderSideEnum, OrderTypeEnum

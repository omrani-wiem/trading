from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from ..models.models import User, Order, Position, Transaction
from ..models.schemas import DashboardSummary, PerformanceMetrics, TransactionResponse


class AccountService:
    """Service de gestion de compte et tableau de bord"""
    
    @staticmethod
    def get_dashboard_summary(db: Session, user_id: int) -> DashboardSummary:
        """Récupère le résumé du tableau de bord"""
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError("User not found")
        
        # Positions ouvertes
        open_positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.is_open == True
        ).count()
        
        # Ordres en attente
        pending_orders = db.query(Order).filter(
            Order.user_id == user_id,
            Order.status.in_(["pending", "open"])
        ).count()
        
        # Trades aujourd'hui
        today = datetime.utcnow().date()
        today_trades = db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == "filled",
            Order.executed_at >= today
        ).count()
        
        # P&L total
        positions = db.query(Position).filter(Position.user_id == user_id).all()
        total_pnl = sum(p.unrealized_pnl + p.realized_pnl for p in positions)
        
        return DashboardSummary(
            total_balance=user.account_balance,
            available_balance=user.available_balance,
            margin_used=user.margin_used,
            total_pnl=total_pnl,
            open_positions=open_positions,
            pending_orders=pending_orders,
            today_trades=today_trades
        )
    
    @staticmethod
    def get_performance_metrics(db: Session, user_id: int) -> PerformanceMetrics:
        """Calcule les métriques de performance"""
        user = db.query(User).filter(User.id == user_id).first()
        
        # Tous les trades fermés
        closed_orders = db.query(Order).filter(
            Order.user_id == user_id,
            Order.status == "filled"
        ).all()
        
        total_trades = len(closed_orders)
        
        # Positions fermées
        closed_positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.is_open == False
        ).all()
        
        winning_trades = len([p for p in closed_positions if p.realized_pnl > 0])
        losing_trades = len([p for p in closed_positions if p.realized_pnl <= 0])
        
        win_rate = (winning_trades / len(closed_positions) * 100) if closed_positions else 0
        
        # P&L total
        total_pnl = sum(p.realized_pnl for p in closed_positions)
        initial_balance = 10000.0  # À récupérer de la config
        total_return = total_pnl
        total_return_percent = (total_pnl / initial_balance) * 100
        
        # Gains/Pertes moyens
        winning_pnls = [p.realized_pnl for p in closed_positions if p.realized_pnl > 0]
        losing_pnls = [p.realized_pnl for p in closed_positions if p.realized_pnl <= 0]
        
        average_win = sum(winning_pnls) / len(winning_pnls) if winning_pnls else 0
        average_loss = sum(losing_pnls) / len(losing_pnls) if losing_pnls else 0
        
        # Profit Factor
        total_wins = sum(winning_pnls) if winning_pnls else 0
        total_losses = abs(sum(losing_pnls)) if losing_pnls else 1
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        # Max Drawdown (simplifié)
        max_drawdown = min(losing_pnls) if losing_pnls else 0
        
        return PerformanceMetrics(
            total_return=total_return,
            total_return_percent=total_return_percent,
            win_rate=win_rate,
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            average_win=average_win,
            average_loss=average_loss,
            profit_factor=profit_factor,
            max_drawdown=abs(max_drawdown)
        )
    
    @staticmethod
    def get_transaction_history(
        db: Session,
        user_id: int,
        limit: int = 50,
        offset: int = 0
    ) -> List[TransactionResponse]:
        """Récupère l'historique des transactions"""
        transactions = db.query(Transaction).filter(
            Transaction.user_id == user_id
        ).order_by(
            Transaction.created_at.desc()
        ).limit(limit).offset(offset).all()
        
        return [TransactionResponse.from_orm(t) for t in transactions]
    
    @staticmethod
    def deposit_funds(db: Session, user_id: int, amount: float) -> Transaction:
        """Dépôt de fonds"""
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError("User not found")
        
        user.account_balance += amount
        user.available_balance += amount
        
        transaction = Transaction(
            user_id=user_id,
            transaction_type="deposit",
            amount=amount,
            balance_after=user.account_balance,
            description=f"Dépôt de {amount}"
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    def withdraw_funds(db: Session, user_id: int, amount: float) -> Transaction:
        """Retrait de fonds"""
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError("User not found")
        
        if user.available_balance < amount:
            raise ValueError("Insufficient funds")
        
        user.account_balance -= amount
        user.available_balance -= amount
        
        transaction = Transaction(
            user_id=user_id,
            transaction_type="withdrawal",
            amount=-amount,
            balance_after=user.account_balance,
            description=f"Retrait de {amount}"
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        return transaction

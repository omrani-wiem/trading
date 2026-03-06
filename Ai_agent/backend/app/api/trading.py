from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from ..config.database import get_db
from ..models.schemas import (
    OrderCreate, OrderResponse, PositionResponse,
    DashboardSummary, PerformanceMetrics, TransactionResponse
)
from ..services.trading_service import TradingService
from ..services.account_service import AccountService
from .auth import get_current_user

router = APIRouter(prefix="/trading", tags=["Trading"])


@router.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Crée un nouvel ordre de trading"""
    try:
        order = TradingService.create_order(db, current_user, order_data)
        return OrderResponse.from_orm(order)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/orders", response_model=List[OrderResponse])
def get_orders(
    status: Optional[str] = None,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère les ordres de l'utilisateur"""
    orders = TradingService.get_user_orders(db, current_user.id, status)
    return [OrderResponse.from_orm(order) for order in orders]


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère un ordre spécifique"""
    from ..models.models import Order
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return OrderResponse.from_orm(order)


@router.delete("/orders/{order_id}")
def cancel_order(
    order_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Annule un ordre"""
    try:
        order = TradingService.cancel_order(db, order_id, current_user.id)
        return {"message": "Order cancelled successfully", "order_id": order.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/positions", response_model=List[PositionResponse])
def get_positions(
    open_only: bool = True,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère les positions de l'utilisateur"""
    positions = TradingService.get_user_positions(db, current_user.id, open_only)
    return [PositionResponse.from_orm(pos) for pos in positions]


@router.post("/positions/{position_id}/close")
def close_position(
    position_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Ferme une position"""
    try:
        position = TradingService.close_position(db, position_id, current_user.id)
        return {"message": "Position closed successfully", "position_id": position.id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère le résumé du tableau de bord"""
    return AccountService.get_dashboard_summary(db, current_user.id)


@router.get("/performance", response_model=PerformanceMetrics)
def get_performance(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère les métriques de performance"""
    return AccountService.get_performance_metrics(db, current_user.id)


@router.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(
    limit: int = 50,
    offset: int = 0,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Récupère l'historique des transactions"""
    return AccountService.get_transaction_history(db, current_user.id, limit, offset)


@router.post("/deposit")
def deposit_funds(
    amount: float,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Effectue un dépôt de fonds"""
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    transaction = AccountService.deposit_funds(db, current_user.id, amount)
    return {
        "message": "Deposit successful",
        "amount": amount,
        "new_balance": transaction.balance_after
    }


@router.post("/withdraw")
def withdraw_funds(
    amount: float,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Effectue un retrait de fonds"""
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    
    try:
        transaction = AccountService.withdraw_funds(db, current_user.id, amount)
        return {
            "message": "Withdrawal successful",
            "amount": amount,
            "new_balance": transaction.balance_after
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

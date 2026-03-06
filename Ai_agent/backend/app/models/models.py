from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from ..config.database import Base


class UserRole(enum.Enum):
    """Rôles utilisateur"""
    USER = "USER"
    ADMIN = "ADMIN"
    TRADER = "TRADER"


class User(Base):
    """Modèle utilisateur avec gestion de compte complète"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    
    # Sécurité & Authentification
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String, nullable=True)
    
    # Rôle et conformité
    role = Column(SQLEnum(UserRole), default=UserRole.USER)
    kyc_verified = Column(Boolean, default=False)  # Know Your Customer
    regulated_account = Column(Boolean, default=True)
    
    # Compte de trading
    account_balance = Column(Float, default=10000.0)  # Solde initial
    available_balance = Column(Float, default=10000.0)
    margin_used = Column(Float, default=0.0)
    
    # Dates
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Relations
    orders = relationship("Order", back_populates="user")
    positions = relationship("Position", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")
    watchlists = relationship("Watchlist", back_populates="user")


class OrderType(enum.Enum):
    """Types d'ordres de trading"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP_LIMIT = "STOP_LIMIT"


class OrderSide(enum.Enum):
    """Côté de l'ordre"""
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(enum.Enum):
    """Statut de l'ordre"""
    PENDING = "PENDING"
    OPEN = "OPEN"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class Order(Base):
    """Modèle d'ordre de trading avec tous les types"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Détails de l'ordre
    symbol = Column(String, nullable=False, index=True)  # ex: AAPL, BTC-USD
    order_type = Column(SQLEnum(OrderType), nullable=False)
    side = Column(SQLEnum(OrderSide), nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING)
    
    # Quantités et prix
    quantity = Column(Float, nullable=False)
    filled_quantity = Column(Float, default=0.0)
    price = Column(Float, nullable=True)  # NULL pour market order
    stop_price = Column(Float, nullable=True)  # Pour stop-loss/take-profit
    limit_price = Column(Float, nullable=True)  # Pour stop-limit
    
    # Exécution
    average_fill_price = Column(Float, nullable=True)
    total_value = Column(Float, nullable=True)
    commission = Column(Float, default=0.0)
    
    # Dates
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    executed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relations
    user = relationship("User", back_populates="orders")


class Position(Base):
    """Positions ouvertes de l'utilisateur"""
    __tablename__ = "positions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Détails de la position
    symbol = Column(String, nullable=False, index=True)
    side = Column(SQLEnum(OrderSide), nullable=False)
    quantity = Column(Float, nullable=False)
    
    # Prix
    entry_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=False)
    stop_loss = Column(Float, nullable=True)
    take_profit = Column(Float, nullable=True)
    
    # Performance
    unrealized_pnl = Column(Float, default=0.0)  # Profit/Loss non réalisé
    realized_pnl = Column(Float, default=0.0)    # Profit/Loss réalisé
    
    # Dates
    opened_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)
    
    is_open = Column(Boolean, default=True)
    
    # Relations
    user = relationship("User", back_populates="positions")


class TransactionType(enum.Enum):
    """Types de transaction"""
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRADE = "TRADE"
    COMMISSION = "COMMISSION"
    DIVIDEND = "DIVIDEND"


class Transaction(Base):
    """Historique des transactions"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Détails de la transaction
    transaction_type = Column(SQLEnum(TransactionType), nullable=False)
    amount = Column(Float, nullable=False)
    balance_after = Column(Float, nullable=False)
    
    # Référence
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    symbol = Column(String, nullable=True)
    description = Column(String)
    
    # Date
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    user = relationship("User", back_populates="transactions")


class Watchlist(Base):
    """Liste de surveillance des symboles"""
    __tablename__ = "watchlists"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False)
    symbols = Column(String)  # JSON string of symbols
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    user = relationship("User", back_populates="watchlists")


class BacktestStrategy(Base):
    """Stratégies de backtest"""
    __tablename__ = "backtest_strategies"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False)
    description = Column(String)
    strategy_code = Column(String)  # Code Python de la stratégie
    
    # Paramètres
    symbols = Column(String)  # JSON
    timeframe = Column(String)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    
    # Résultats
    total_return = Column(Float)
    sharpe_ratio = Column(Float)
    max_drawdown = Column(Float)
    win_rate = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

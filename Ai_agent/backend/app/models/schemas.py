from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ========== Enums ==========
class OrderTypeEnum(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP_LIMIT = "STOP_LIMIT"


class OrderSideEnum(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatusEnum(str, Enum):
    PENDING = "PENDING"
    OPEN = "OPEN"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


# ========== User Schemas ==========
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    two_factor_enabled: bool
    kyc_verified: bool
    account_balance: float
    available_balance: float
    margin_used: float
    created_at: datetime
    
    class Config:
        from_attributes = True


# ========== Token Schemas ==========
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    username: Optional[str] = None


# ========== Order Schemas ==========
class OrderCreate(BaseModel):
    symbol: str = Field(..., description="Symbole de trading (ex: AAPL, BTC-USD)")
    order_type: OrderTypeEnum
    side: OrderSideEnum
    quantity: float = Field(..., gt=0)
    price: Optional[float] = None
    stop_price: Optional[float] = None
    limit_price: Optional[float] = None


class OrderResponse(BaseModel):
    id: int
    user_id: int
    symbol: str
    order_type: str
    side: str
    status: str
    quantity: float
    filled_quantity: float
    price: Optional[float]
    stop_price: Optional[float]
    limit_price: Optional[float]
    average_fill_price: Optional[float]
    total_value: Optional[float]
    commission: float
    created_at: datetime
    executed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ========== Position Schemas ==========
class PositionResponse(BaseModel):
    id: int
    symbol: str
    side: str
    quantity: float
    entry_price: float
    current_price: float
    stop_loss: Optional[float]
    take_profit: Optional[float]
    unrealized_pnl: float
    realized_pnl: float
    opened_at: datetime
    is_open: bool
    
    class Config:
        from_attributes = True


# ========== Transaction Schemas ==========
class TransactionResponse(BaseModel):
    id: int
    transaction_type: str
    amount: float
    balance_after: float
    symbol: Optional[str]
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ========== Market Data Schemas ==========
class MarketQuote(BaseModel):
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: float
    timestamp: datetime


class Candle(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class MarketDataResponse(BaseModel):
    symbol: str
    candles: List[Candle]
    interval: str


# ========== Dashboard Schemas ==========
class DashboardSummary(BaseModel):
    total_balance: float
    available_balance: float
    margin_used: float
    total_pnl: float
    open_positions: int
    pending_orders: int
    today_trades: int


class PerformanceMetrics(BaseModel):
    total_return: float
    total_return_percent: float
    win_rate: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    average_win: float
    average_loss: float
    profit_factor: float
    max_drawdown: float


# ========== Portfolio Schemas ==========
class PortfolioHolding(BaseModel):
    symbol: str
    side: str
    quantity: float
    current_price: float
    market_value: float
    allocation_percent: float
    unrealized_pnl: float


class PortfolioRecommendation(BaseModel):
    title: str
    detail: str
    priority: str
    action: str


class PortfolioInsightsResponse(BaseModel):
    total_portfolio_value: float
    invested_value: float
    cash_value: float
    cash_ratio_percent: float
    concentration_score: float
    risk_level: str
    profile_used: str
    holdings_count: int
    top_holding_symbol: Optional[str] = None
    holdings: List[PortfolioHolding]
    recommendations: List[PortfolioRecommendation]


# ========== Economic Calendar Schemas ==========
class EconomicEvent(BaseModel):
    id: str
    date: datetime
    country: str
    event: str
    impact: str  # low, medium, high
    forecast: Optional[str]
    previous: Optional[str]
    actual: Optional[str]


# ========== News Schemas ==========
class NewsArticle(BaseModel):
    id: str
    title: str
    summary: str
    source: str
    url: str
    published_at: datetime
    sentiment: Optional[str]  # positive, neutral, negative


# ========== Backtest Schemas ==========
class BacktestCreate(BaseModel):
    name: str
    description: Optional[str]
    strategy_code: str
    symbols: List[str]
    timeframe: str
    start_date: datetime
    end_date: datetime
    initial_capital: float = 10000.0


class BacktestResult(BaseModel):
    total_return: float
    total_return_percent: float
    sharpe_ratio: float
    max_drawdown: float
    max_drawdown_percent: float
    win_rate: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    profit_factor: float
    average_trade: float

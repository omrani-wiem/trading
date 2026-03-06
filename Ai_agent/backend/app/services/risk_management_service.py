"""
Service de gestion des risques avancée
Calcule les métriques de risque et gère l'exposition du portefeuille
"""

from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from ..models.models import User, Position, Order, Transaction
import numpy as np
import logging

logger = logging.getLogger(__name__)


class RiskManagementService:
    """Service de gestion des risques du portefeuille"""
    
    @staticmethod
    def calculate_portfolio_risk(db: Session, user: User) -> Dict:
        """Calcule les métriques de risque du portefeuille"""
        try:
            positions = db.query(Position).filter(
                Position.user_id == user.id,
                Position.quantity > 0
            ).all()
            
            if not positions:
                return {
                    "total_value": user.balance,
                    "cash": user.balance,
                    "invested": 0.0,
                    "total_risk": 0.0,
                    "risk_percentage": 0.0,
                    "positions_count": 0,
                    "message": "No positions"
                }
            
            # Valeur totale du portefeuille
            total_portfolio_value = user.balance
            total_invested = 0.0
            positions_data = []
            
            for position in positions:
                position_value = position.quantity * position.average_price
                total_invested += position_value
                
                # Risque par position (basé sur la volatilité estimée)
                # En simulation, on utilise un estimate
                estimated_volatility = 0.02  # 2% volatilité journalière par défaut
                position_risk = position_value * estimated_volatility
                
                positions_data.append({
                    "symbol": position.symbol,
                    "quantity": position.quantity,
                    "value": position_value,
                    "risk": position_risk,
                    "weight": 0.0  # Sera calculé après
                })
            
            total_portfolio_value += total_invested
            
            # Calculer les poids
            for pos in positions_data:
                pos['weight'] = (pos['value'] / total_portfolio_value) * 100
            
            # Risque total (simplifié)
            total_risk = sum(p['risk'] for p in positions_data)
            risk_percentage = (total_risk / total_portfolio_value) * 100
            
            # Vérifier la concentration
            concentration_warning = any(p['weight'] > 20 for p in positions_data)
            
            return {
                "total_value": total_portfolio_value,
                "cash": user.balance,
                "invested": total_invested,
                "total_risk": total_risk,
                "risk_percentage": risk_percentage,
                "positions_count": len(positions),
                "positions": positions_data,
                "concentration_warning": concentration_warning,
                "diversification_score": RiskManagementService._calculate_diversification_score(positions_data),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating portfolio risk: {e}")
            raise
    
    @staticmethod
    def _calculate_diversification_score(positions: List[Dict]) -> str:
        """Calcule un score de diversification"""
        if len(positions) == 0:
            return "N/A"
        elif len(positions) == 1:
            return "POOR - Single asset"
        elif len(positions) <= 3:
            return "LOW - Few assets"
        elif len(positions) <= 7:
            # Vérifier la concentration
            max_weight = max(p['weight'] for p in positions)
            if max_weight > 30:
                return "MEDIUM - Good count but concentrated"
            return "GOOD - Well spread"
        else:
            max_weight = max(p['weight'] for p in positions)
            if max_weight < 15:
                return "EXCELLENT - Highly diversified"
            return "GOOD - Many assets"
    
    @staticmethod
    def calculate_var(
        portfolio_value: float,
        daily_volatility: float,
        confidence_level: float = 0.95,
        time_horizon: int = 1
    ) -> Dict:
        """
        Calcule la Value at Risk (VaR)
        VaR = Valeur du portefeuille × Volatilité × Z-score
        """
        from scipy import stats
        
        # Z-score pour le niveau de confiance
        z_scores = {
            0.90: 1.28,
            0.95: 1.645,
            0.99: 2.326
        }
        
        z_score = z_scores.get(confidence_level, 1.645)
        
        # VaR pour 1 jour
        var_1_day = portfolio_value * daily_volatility * z_score
        
        # VaR pour l'horizon temporel (racine carrée du temps)
        var_period = var_1_day * np.sqrt(time_horizon)
        
        return {
            "portfolio_value": portfolio_value,
            "confidence_level": confidence_level * 100,
            "time_horizon_days": time_horizon,
            "daily_volatility": daily_volatility * 100,
            "var_amount": var_period,
            "var_percentage": (var_period / portfolio_value) * 100,
            "interpretation": f"There is a {confidence_level*100}% chance that losses will not exceed {var_period:.2f} over {time_horizon} day(s)"
        }
    
    @staticmethod
    def calculate_sharpe_ratio(
        returns: List[float],
        risk_free_rate: float = 0.02
    ) -> float:
        """
        Calcule le ratio de Sharpe
        Sharpe = (Rendement moyen - Taux sans risque) / Écart-type des rendements
        """
        if not returns or len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        avg_return = np.mean(returns_array)
        std_return = np.std(returns_array)
        
        if std_return == 0:
            return 0.0
        
        # Annualiser (supposant des rendements journaliers)
        sharpe = ((avg_return - risk_free_rate / 252) * 252) / (std_return * np.sqrt(252))
        
        return float(sharpe)
    
    @staticmethod
    def calculate_max_drawdown(prices: List[float]) -> Dict:
        """Calcule le drawdown maximum"""
        if not prices or len(prices) < 2:
            return {
                "max_drawdown": 0.0,
                "max_drawdown_pct": 0.0,
                "peak_value": 0.0,
                "trough_value": 0.0
            }
        
        prices_array = np.array(prices)
        
        # Calculer le maximum cumulatif
        cummax = np.maximum.accumulate(prices_array)
        
        # Calculer les drawdowns
        drawdowns = (prices_array - cummax) / cummax
        
        # Trouver le drawdown maximum
        max_dd = np.min(drawdowns)
        max_dd_idx = np.argmin(drawdowns)
        
        # Trouver le pic avant le drawdown
        peak_idx = np.argmax(cummax[:max_dd_idx + 1])
        
        return {
            "max_drawdown": float(prices_array[peak_idx] - prices_array[max_dd_idx]),
            "max_drawdown_pct": float(max_dd * 100),
            "peak_value": float(prices_array[peak_idx]),
            "trough_value": float(prices_array[max_dd_idx]),
            "peak_date_index": int(peak_idx),
            "trough_date_index": int(max_dd_idx)
        }
    
    @staticmethod
    def check_margin_requirements(
        account_balance: float,
        position_value: float,
        margin_requirement: float = 0.25
    ) -> Dict:
        """Vérifie si les exigences de marge sont respectées"""
        
        required_margin = position_value * margin_requirement
        available_margin = account_balance
        
        margin_ratio = (available_margin / required_margin) if required_margin > 0 else 0
        
        status = "OK"
        if margin_ratio < 1.0:
            status = "INSUFFICIENT"
        elif margin_ratio < 1.5:
            status = "WARNING"
        
        return {
            "account_balance": account_balance,
            "position_value": position_value,
            "required_margin": required_margin,
            "available_margin": available_margin,
            "margin_ratio": margin_ratio,
            "status": status,
            "can_open_position": margin_ratio >= 1.0
        }
    
    @staticmethod
    def suggest_stop_loss(
        entry_price: float,
        risk_tolerance: str = "MEDIUM",
        atr: Optional[float] = None
    ) -> Dict:
        """Suggère un niveau de stop loss basé sur le profil de risque"""
        
        # Pourcentages de risque selon tolérance
        risk_percentages = {
            "CONSERVATIVE": 0.02,  # 2%
            "MEDIUM": 0.05,        # 5%
            "AGGRESSIVE": 0.10     # 10%
        }
        
        risk_pct = risk_percentages.get(risk_tolerance.upper(), 0.05)
        
        # Stop loss basé sur pourcentage
        stop_loss_pct = entry_price * (1 - risk_pct)
        
        suggestions = {
            "entry_price": entry_price,
            "risk_tolerance": risk_tolerance,
            "percentage_stop_loss": stop_loss_pct,
            "risk_amount": entry_price - stop_loss_pct,
            "risk_percentage": risk_pct * 100
        }
        
        # Si ATR disponible, ajouter stop loss basé sur ATR
        if atr:
            # Stop loss à 2 × ATR (méthode classique)
            atr_stop_loss = entry_price - (2 * atr)
            suggestions['atr_stop_loss'] = atr_stop_loss
            suggestions['atr_value'] = atr
            suggestions['recommended'] = "atr_stop_loss"
        else:
            suggestions['recommended'] = "percentage_stop_loss"
        
        return suggestions
    
    @staticmethod
    def suggest_take_profit(
        entry_price: float,
        stop_loss: float,
        risk_reward_ratio: float = 2.0
    ) -> Dict:
        """Suggère un niveau de take profit basé sur le ratio risque/récompense"""
        
        risk = abs(entry_price - stop_loss)
        reward = risk * risk_reward_ratio
        take_profit = entry_price + reward
        
        return {
            "entry_price": entry_price,
            "stop_loss": stop_loss,
            "risk": risk,
            "reward": reward,
            "risk_reward_ratio": risk_reward_ratio,
            "take_profit": take_profit,
            "potential_gain_pct": (reward / entry_price) * 100,
            "potential_loss_pct": (risk / entry_price) * 100
        }


class PerformanceAnalysisService:
    """Service d'analyse de performance du trading"""
    
    @staticmethod
    def calculate_trading_stats(db: Session, user: User, days: int = 30) -> Dict:
        """Calcule les statistiques de trading sur une période"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Récupérer tous les ordres exécutés
            orders = db.query(Order).filter(
                Order.user_id == user.id,
                Order.status == "FILLED",
                Order.created_at >= start_date
            ).all()
            
            if not orders:
                return {
                    "period_days": days,
                    "total_trades": 0,
                    "message": "No trades in this period"
                }
            
            # Récupérer les transactions
            transactions = db.query(Transaction).filter(
                Transaction.user_id == user.id,
                Transaction.created_at >= start_date
            ).all()
            
            # Calculer les statistiques
            total_trades = len(orders)
            buy_orders = [o for o in orders if o.side == "BUY"]
            sell_orders = [o for o in orders if o.side == "SELL"]
            
            # Calcul P&L
            total_profit_loss = sum(t.amount for t in transactions if t.transaction_type == "PROFIT")
            total_profit_loss -= sum(abs(t.amount) for t in transactions if t.transaction_type == "LOSS")
            
            # Commissions payées
            total_commissions = sum(o.commission or 0 for o in orders)
            
            # Win rate (simplifié)
            profitable_trades = len([t for t in transactions if t.transaction_type == "PROFIT"])
            win_rate = (profitable_trades / total_trades * 100) if total_trades > 0 else 0
            
            # Volume tradé
            total_volume = sum(o.quantity * o.filled_price for o in orders if o.filled_price)
            
            return {
                "period_days": days,
                "start_date": start_date.isoformat(),
                "total_trades": total_trades,
                "buy_orders": len(buy_orders),
                "sell_orders": len(sell_orders),
                "total_profit_loss": total_profit_loss,
                "total_commissions": total_commissions,
                "net_profit_loss": total_profit_loss - total_commissions,
                "win_rate": win_rate,
                "total_volume": total_volume,
                "average_trade_size": total_volume / total_trades if total_trades > 0 else 0,
                "profitable_trades": profitable_trades,
                "losing_trades": total_trades - profitable_trades,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating trading stats: {e}")
            raise
    
    @staticmethod
    def get_equity_curve(db: Session, user: User, days: int = 30) -> Dict:
        """Génère la courbe d'équité du compte"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Récupérer toutes les transactions dans l'ordre chronologique
            transactions = db.query(Transaction).filter(
                Transaction.user_id == user.id,
                Transaction.created_at >= start_date
            ).order_by(Transaction.created_at).all()
            
            # Calculer l'équité au fil du temps
            equity_points = []
            current_equity = user.balance  # Solde actuel
            
            # Reconstituer l'historique en partant d'aujourd'hui
            for transaction in reversed(transactions):
                if transaction.transaction_type in ["BUY", "WITHDRAWAL"]:
                    current_equity += abs(transaction.amount)
                elif transaction.transaction_type in ["SELL", "DEPOSIT", "PROFIT"]:
                    current_equity -= abs(transaction.amount)
                
                equity_points.insert(0, {
                    "date": transaction.created_at.isoformat(),
                    "equity": current_equity,
                    "transaction_type": transaction.transaction_type
                })
            
            # Ajouter le point actuel
            equity_points.append({
                "date": datetime.now().isoformat(),
                "equity": user.balance,
                "transaction_type": "CURRENT"
            })
            
            # Calculer les statistiques
            if len(equity_points) >= 2:
                initial_equity = equity_points[0]['equity']
                current_equity = equity_points[-1]['equity']
                total_return = current_equity - initial_equity
                total_return_pct = (total_return / initial_equity * 100) if initial_equity > 0 else 0
            else:
                total_return = 0
                total_return_pct = 0
            
            return {
                "period_days": days,
                "equity_curve": equity_points,
                "initial_equity": equity_points[0]['equity'] if equity_points else user.balance,
                "current_equity": user.balance,
                "total_return": total_return,
                "total_return_pct": total_return_pct,
                "data_points": len(equity_points)
            }
            
        except Exception as e:
            logger.error(f"Error generating equity curve: {e}")
            raise

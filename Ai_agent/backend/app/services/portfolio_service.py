from __future__ import annotations

from typing import Any
from sqlalchemy.orm import Session

from ..models.models import Position, User


class PortfolioService:
    """Compute portfolio allocation and generate actionable recommendations."""

    @staticmethod
    def get_portfolio_insights(db: Session, user_id: int, profile: str = "equilibre") -> dict[str, Any]:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")

        positions = db.query(Position).filter(
            Position.user_id == user_id,
            Position.is_open == True,
        ).all()

        invested_value = 0.0
        holdings = []

        for position in positions:
            market_value = float(position.quantity * position.current_price)
            invested_value += market_value
            holdings.append(
                {
                    "symbol": position.symbol,
                    "side": position.side.value if hasattr(position.side, "value") else str(position.side),
                    "quantity": float(position.quantity),
                    "current_price": float(position.current_price),
                    "market_value": market_value,
                    "allocation_percent": 0.0,
                    "unrealized_pnl": float(position.unrealized_pnl),
                }
            )

        cash_value = float(user.available_balance)
        total_portfolio_value = invested_value + cash_value

        if total_portfolio_value > 0:
            cash_ratio_percent = (cash_value / total_portfolio_value) * 100
        else:
            cash_ratio_percent = 100.0

        # Compute allocation per position in the total portfolio (cash + invested).
        for holding in holdings:
            if total_portfolio_value > 0:
                holding["allocation_percent"] = (holding["market_value"] / total_portfolio_value) * 100

        holdings.sort(key=lambda h: h["market_value"], reverse=True)

        top_holding_symbol = holdings[0]["symbol"] if holdings else None
        top_holding_weight = holdings[0]["allocation_percent"] if holdings else 0.0

        concentration_score = min(top_holding_weight, 100.0)

        normalized_profile = profile.strip().lower() if profile else "equilibre"
        if normalized_profile not in {"prudent", "equilibre", "agressif"}:
            normalized_profile = "equilibre"

        profile_rules = {
            "prudent": {
                "high_concentration": 35,
                "medium_concentration": 25,
                "low_cash": 20,
                "medium_cash": 30,
                "target_cash_min": 20,
                "target_cash_max": 40,
            },
            "equilibre": {
                "high_concentration": 45,
                "medium_concentration": 30,
                "low_cash": 10,
                "medium_cash": 20,
                "target_cash_min": 15,
                "target_cash_max": 25,
            },
            "agressif": {
                "high_concentration": 55,
                "medium_concentration": 40,
                "low_cash": 5,
                "medium_cash": 12,
                "target_cash_min": 5,
                "target_cash_max": 15,
            },
        }
        rules = profile_rules[normalized_profile]

        # Heuristic risk level based on profile-adjusted concentration and cash buffer.
        risk_level = "LOW"
        if concentration_score >= rules["high_concentration"] or cash_ratio_percent < rules["low_cash"]:
            risk_level = "HIGH"
        elif concentration_score >= rules["medium_concentration"] or cash_ratio_percent < rules["medium_cash"]:
            risk_level = "MEDIUM"

        recommendations = PortfolioService._build_recommendations(
            holdings=holdings,
            cash_ratio_percent=cash_ratio_percent,
            concentration_score=concentration_score,
            risk_level=risk_level,
            profile=normalized_profile,
            target_cash_min=rules["target_cash_min"],
            target_cash_max=rules["target_cash_max"],
            high_concentration=rules["high_concentration"],
            medium_concentration=rules["medium_concentration"],
        )

        return {
            "total_portfolio_value": round(total_portfolio_value, 2),
            "invested_value": round(invested_value, 2),
            "cash_value": round(cash_value, 2),
            "cash_ratio_percent": round(cash_ratio_percent, 2),
            "concentration_score": round(concentration_score, 2),
            "risk_level": risk_level,
            "profile_used": normalized_profile,
            "holdings_count": len(holdings),
            "top_holding_symbol": top_holding_symbol,
            "holdings": holdings,
            "recommendations": recommendations,
        }

    @staticmethod
    def _build_recommendations(
        holdings: list[dict[str, Any]],
        cash_ratio_percent: float,
        concentration_score: float,
        risk_level: str,
        profile: str,
        target_cash_min: int,
        target_cash_max: int,
        high_concentration: int,
        medium_concentration: int,
    ) -> list[dict[str, str]]:
        recommendations: list[dict[str, str]] = []

        if not holdings:
            return [
                {
                    "title": "Portefeuille vide",
                    "detail": f"Commence avec 2 a 4 positions de secteurs differents, selon un profil {profile}.",
                    "priority": "HIGH",
                    "action": "Construire une allocation initiale diversifiee",
                }
            ]

        if concentration_score >= high_concentration:
            recommendations.append(
                {
                    "title": "Concentration elevee sur une seule action",
                    "detail": f"Ton exposition principale depasse {concentration_score:.1f}%. C'est aggressif pour un portefeuille retail.",
                    "priority": "HIGH",
                    "action": "Reduire la position dominante vers 25-30% maximum",
                }
            )
        elif concentration_score >= medium_concentration:
            recommendations.append(
                {
                    "title": "Concentration moderee",
                    "detail": f"La plus grosse ligne pese {concentration_score:.1f}%. C'est acceptable mais a surveiller.",
                    "priority": "MEDIUM",
                    "action": "Reequilibrer progressivement si la volatilite augmente",
                }
            )

        if cash_ratio_percent < target_cash_min:
            recommendations.append(
                {
                    "title": "Coussin de liquidite faible",
                    "detail": f"Seulement {cash_ratio_percent:.1f}% en cash. Tu as peu de marge pour saisir des opportunites ou absorber une baisse.",
                    "priority": "HIGH",
                    "action": f"Remonter le cash vers {target_cash_min}% a {target_cash_max}% pour ton profil",
                }
            )
        elif cash_ratio_percent > 50:
            recommendations.append(
                {
                    "title": "Cash dominant",
                    "detail": f"Tu conserves {cash_ratio_percent:.1f}% de liquidites. Protection elevee mais rendement potentiel limite.",
                    "priority": "LOW",
                    "action": "Entrer en plusieurs paliers sur des actifs de qualite",
                }
            )

        losers = [h for h in holdings if h["unrealized_pnl"] < 0]
        if losers:
            worst = min(losers, key=lambda h: h["unrealized_pnl"])
            recommendations.append(
                {
                    "title": "Position en perte a surveiller",
                    "detail": f"{worst['symbol']} est actuellement la ligne la plus faible ({worst['unrealized_pnl']:.2f}).",
                    "priority": "MEDIUM",
                    "action": "Verifier le plan de sortie: stop-loss, reduction, ou maintien justifie",
                }
            )

        if risk_level == "HIGH":
            recommendations.append(
                {
                    "title": "Niveau de risque global eleve",
                    "detail": f"Le portefeuille est sensible a un choc de marche pour un profil {profile}.",
                    "priority": "HIGH",
                    "action": "Limiter chaque nouvelle ligne a 5-10% du portefeuille",
                }
            )

        if not recommendations:
            recommendations.append(
                {
                    "title": "Allocation saine",
                    "detail": "Le portefeuille est globalement equilibre selon les regles de base de gestion du risque.",
                    "priority": "LOW",
                    "action": "Maintenir un reequilibrage mensuel et des stops coherents",
                }
            )

        return recommendations

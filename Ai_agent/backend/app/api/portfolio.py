from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..config.database import get_db
from ..models.schemas import PortfolioInsightsResponse
from ..services.portfolio_service import PortfolioService
from .auth import get_current_user

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


@router.get("/insights", response_model=PortfolioInsightsResponse)
def get_portfolio_insights(
    profile: Literal["prudent", "equilibre", "agressif"] = Query("equilibre"),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return allocation and practical recommendations for portfolio management."""
    try:
        return PortfolioService.get_portfolio_insights(db, current_user.id, profile)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

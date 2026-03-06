"""
API endpoints pour les recommandations de trading
"""

from fastapi import APIRouter, Depends, Query
from typing import List, Optional
from sqlalchemy.orm import Session
import logging

from ..config.database import get_db
from ..models.models import User
from ..services.recommendation_service import RecommendationService
from .auth import get_current_user

router = APIRouter(prefix="/recommendations", tags=["recommendations"])
logger = logging.getLogger(__name__)


@router.get("/market")
async def get_market_recommendations(
    symbols: Optional[str] = Query(None, description="Symboles séparés par des virgules"),
    current_user: User = Depends(get_current_user)
):
    """
    Obtenir des recommandations pour les actions du marché
    """
    try:
        symbol_list = None
        if symbols:
            symbol_list = [s.strip().upper() for s in symbols.split(',')]
        
        recommendations = await RecommendationService.get_recommendations(symbol_list)
        
        return {
            "success": True,
            "data": recommendations,
            "count": len(recommendations)
        }
    
    except Exception as e:
        logger.error(f"Error getting market recommendations: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/symbol/{symbol}")
async def get_symbol_recommendation(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    """
    Obtenir une recommandation détaillée pour un symbole spécifique
    """
    try:
        recommendations = await RecommendationService.get_recommendations([symbol.upper()])
        
        if not recommendations:
            return {
                "success": False,
                "error": f"Impossible d'analyser {symbol}"
            }
        
        return {
            "success": True,
            "data": recommendations[0]
        }
    
    except Exception as e:
        logger.error(f"Error getting recommendation for {symbol}: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/watchlist")
async def get_watchlist_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtenir des recommandations pour la watchlist de l'utilisateur
    """
    try:
        # TODO: Récupérer la watchlist de l'utilisateur depuis la DB
        # Pour l'instant, utiliser une liste par défaut
        default_watchlist = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA']
        
        recommendations = await RecommendationService.get_watchlist_recommendations(default_watchlist)
        
        return {
            "success": True,
            "data": recommendations,
            "count": len(recommendations)
        }
    
    except Exception as e:
        logger.error(f"Error getting watchlist recommendations: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/top-buy")
async def get_top_buy_recommendations(
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_user)
):
    """
    Obtenir les meilleures opportunités d'achat
    """
    try:
        recommendations = await RecommendationService.get_recommendations()
        
        # Filtrer les recommandations d'achat
        buy_recommendations = [
            r for r in recommendations 
            if r['action'] == 'BUY' and r['score'] > 0
        ]
        
        # Limiter le nombre de résultats
        buy_recommendations = buy_recommendations[:limit]
        
        return {
            "success": True,
            "data": buy_recommendations,
            "count": len(buy_recommendations)
        }
    
    except Exception as e:
        logger.error(f"Error getting top buy recommendations: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/top-sell")
async def get_top_sell_recommendations(
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_user)
):
    """
    Obtenir les positions à vendre en priorité
    """
    try:
        recommendations = await RecommendationService.get_recommendations()
        
        # Filtrer les recommandations de vente
        sell_recommendations = [
            r for r in recommendations 
            if r['action'] == 'SELL' and r['score'] < 0
        ]
        
        # Limiter le nombre de résultats
        sell_recommendations = sell_recommendations[:limit]
        
        return {
            "success": True,
            "data": sell_recommendations,
            "count": len(sell_recommendations)
        }
    
    except Exception as e:
        logger.error(f"Error getting top sell recommendations: {e}")
        return {
            "success": False,
            "error": str(e)
        }

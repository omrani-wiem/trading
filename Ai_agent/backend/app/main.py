from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from .config.settings import settings
from .config.database import engine, Base
from .api import auth, trading, market, analysis, screener, recommendations, portfolio, monitoring, prediction
from .services.dataset_service import dataset_service

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer les tables
Base.metadata.create_all(bind=engine)

# Créer l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="""
    🚀 Plateforme de Trading Professionnelle
    
    ## Fonctionnalités
    
    * **Authentification sécurisée** - JWT + 2FA
    * **Trading en temps réel** - Ordres market, limit, stop-loss, take-profit
    * **Gestion de compte** - Dashboard, solde, positions, historique
    * **Données de marché** - Graphiques temps réel, indicateurs techniques
    * **Analyse technique** - RSI, MACD, Bollinger Bands, etc.
    * **Backtest** - Test de stratégies sur données historiques
    * **Calendrier économique** - Événements importants
    * **Actualités financières** - Flux d'informations en temps réel
    * **Conformité réglementaire** - AMF/FCA compliant
    
    ## Sécurité
    
    ✅ Authentification à deux facteurs (2FA)
    ✅ Tokens JWT sécurisés
    ✅ Validation KYC
    ✅ Comptes réglementés
    """
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routers
app.include_router(auth.router)
app.include_router(trading.router)
app.include_router(market.router)
app.include_router(analysis.router)
app.include_router(screener.router)
app.include_router(recommendations.router)
app.include_router(portfolio.router)
app.include_router(monitoring.router)
app.include_router(prediction.router)


@app.on_event("startup")
async def startup_event():
    """Pré-charger les datasets au démarrage"""
    logger.info("🚀 Démarrage du serveur...")
    try:
        logger.info("📊 Pré-chargement des datasets en cache...")
        raw_data = dataset_service.load_all_datasets()
        logger.info(f"✅ Données brutes chargées: {len(raw_data)} lignes")
        logger.info(f"Colonnes: {list(raw_data.columns)}")
        
        clean_data = dataset_service.clean_dataset(raw_data)
        logger.info(f"✅ Dataset nettoyé: {len(clean_data)} lignes")
        
        symbols = dataset_service.get_available_symbols(clean_data)
        
        # Stocker en cache global (même cache que prediction.py)
        from .api import prediction as pred_api
        pred_api._dataset_cache = clean_data
        pred_api._dataset_symbols = symbols
        
        logger.info(f"✅ {len(symbols)} symboles pré-chargés en cache (SFBT, BT, BIAT, etc.)")
        logger.info(f"✅ {len(clean_data)} enregistrements disponibles")
    except Exception as e:
        import traceback
        logger.error(f"❌ Erreur lors du pré-chargement: {e}")
        logger.error(traceback.format_exc())


@app.on_event("shutdown")
async def shutdown_event():
    """Event de fermeture"""
    logger.info("🛑 Arrêt du serveur...")

def root():
    """Endpoint racine"""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "running",
        "regulation": settings.REGULATED_BY,
        "docs": "/docs",
        "features": {
            "real_time_trading": True,
            "technical_analysis": True,
            "backtesting": True,
            "economic_calendar": True,
            "news_feed": True,
            "two_factor_auth": True,
            "kyc_verification": True,
            "regulated_account": True
        }
    }


@app.get("/health")
def health_check():
    """Vérification de santé de l'API"""
    return {
        "status": "healthy",
        "regulation_enabled": settings.REGULATION_ENABLED,
        "regulated_by": settings.REGULATED_BY
    }


# WebSocket pour les données en temps réel
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


manager = ConnectionManager()


@app.websocket("/ws/market/{symbol}")
async def websocket_market_data(websocket: WebSocket, symbol: str):
    """WebSocket pour les données de marché en temps réel"""
    await manager.connect(websocket)
    try:
        while True:
            # Simuler l'envoi de données en temps réel
            from .services.market_service import MarketDataService
            import asyncio
            
            try:
                quote = await MarketDataService.get_quote(symbol)
                await websocket.send_json({
                    "type": "quote",
                    "data": {
                        "symbol": quote.symbol,
                        "price": quote.price,
                        "change": quote.change,
                        "change_percent": quote.change_percent,
                        "volume": quote.volume,
                        "timestamp": quote.timestamp.isoformat()
                    }
                })
            except Exception as e:
                logger.error(f"Error sending market data: {e}")
            
            await asyncio.sleep(1)  # Mise à jour chaque seconde
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"Client disconnected from {symbol} stream")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Gestionnaire d'exceptions global"""
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

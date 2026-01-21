"""
라우터 모듈 패키지
"""
from .stocks import router as stocks_router
from .predictions import router as predictions_router
from .watchlist import router as watchlist_router
from .settings import router as settings_router

__all__ = [
    "stocks_router",
    "predictions_router", 
    "watchlist_router",
    "settings_router"
]

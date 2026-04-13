from app.api.images import router as images_router
from app.api.search import router as search_router
from app.api.crawler import router as crawler_router
from app.api.folders import router as folders_router

__all__ = ["images_router", "search_router", "crawler_router", "folders_router"]

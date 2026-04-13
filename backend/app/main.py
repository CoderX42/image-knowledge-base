from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.core.vector_db import init_qdrant
from app.api import images_router, search_router, crawler_router, folders_router

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Image Knowledge Base API - AI-powered image categorization and search"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(images_router)
app.include_router(search_router)
app.include_router(crawler_router)
app.include_router(folders_router)


@app.on_event("startup")
async def startup():
    await init_db()
    try:
        init_qdrant()
    except Exception as e:
        print(f"Qdrant init warning: {e}")


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.folder import Folder
from app.services.crawler import crawler_service
from app.services.folder_sync import folder_sync_service
from app.services.image_processor import image_processor
from app.api.images import process_image_task
import json
from typing import List
from pydantic import BaseModel

router = APIRouter(prefix="/api/crawler", tags=["crawler"])


class CrawlRequest(BaseModel):
    url: str
    max_images: int = 20
    output_dir: str = "./uploads/crawler"


class FolderRequest(BaseModel):
    name: str
    path: str
    scan_interval: int = 300


@router.post("/start")
async def start_crawler(
    request: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    async def crawl_task():
        saved_paths = await crawler_service.crawl_and_save(
            request.url,
            request.output_dir,
            request.max_images
        )
        return saved_paths

    return {"status": "started", "url": request.url}


@router.post("/crawl-sync")
async def crawl_sync(
    request: CrawlRequest,
    db: AsyncSession = Depends(get_db)
):
    saved_paths = await crawler_service.crawl_and_save(
        request.url,
        request.output_dir,
        request.max_images
    )

    processed = []
    for path in saved_paths:
        try:
            image_id = await process_image_task(path, db)
            processed.append({"path": path, "image_id": image_id})
        except Exception as e:
            processed.append({"path": path, "error": str(e)})

    return {"crawled": len(saved_paths), "processed": processed}


@router.get("/status")
async def get_crawler_status():
    return {
        "visited_count": len(crawler_service.visited_hashes),
        "is_active": crawler_service.session is not None
    }

from fastapi import APIRouter, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.vector_db import qdrant_client as qdrant
from app.core.config import settings
from app.models.image import Image
import json
import numpy as np

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("/semantic")
async def semantic_search(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    from app.services.clip_service import clip_service

    query_vector = clip_service.encode_text(q).tolist()

    results = qdrant.search(
        collection_name=settings.QDRANT_COLLECTION,
        query_vector=query_vector,
        limit=limit
    )

    image_ids = [r.id for r in results]

    if not image_ids:
        return {"results": []}

    db_result = await db.execute(
        select(Image).where(Image.id.in_(image_ids))
    )
    images = {img.id: img for img in db_result.scalars().all()}

    search_results = []
    for r in results:
        if r.id in images:
            img = images[r.id]
            search_results.append({
                "id": img.id,
                "filename": img.filename,
                "thumbnail_path": img.thumbnail_path,
                "score": r.score,
                "ai_tags": json.loads(img.ai_tags) if img.ai_tags else [],
                "ocr_text": img.ocr_text
            })

    return {"results": search_results}


@router.get("/keyword")
async def keyword_search(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import or_

    query = select(Image).where(
        or_(
            Image.ai_tags.ilike(f"%{q}%"),
            Image.ocr_text.ilike(f"%{q}%"),
            Image.ai_description.ilike(f"%{q}%"),
            Image.original_filename.ilike(f"%{q}%")
        )
    ).limit(limit)

    result = await db.execute(query)
    images = result.scalars().all()

    return {
        "results": [
            {
                "id": img.id,
                "filename": img.filename,
                "thumbnail_path": img.thumbnail_path,
                "ai_tags": json.loads(img.ai_tags) if img.ai_tags else [],
                "ocr_text": img.ocr_text,
                "ai_description": img.ai_description
            }
            for img in images
        ]
    }


@router.get("/by-tag/{tag}")
async def search_by_tag(
    tag: str,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    query = select(Image).where(Image.ai_tags.ilike(f"%{tag}%")).limit(limit)
    result = await db.execute(query)
    images = result.scalars().all()

    return {
        "results": [
            {
                "id": img.id,
                "filename": img.filename,
                "thumbnail_path": img.thumbnail_path,
                "ai_tags": json.loads(img.ai_tags) if img.ai_tags else [],
                "created_at": img.created_at.isoformat() if img.created_at else None
            }
            for img in images
        ]
    }


@router.get("/hybrid")
async def hybrid_search(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    semantic_results = await semantic_search(q, limit, db)
    keyword_results = await keyword_search(q, limit, db)

    all_results = {}
    for r in semantic_results["results"]:
        r["match_type"] = "semantic"
        all_results[r["id"]] = r
    for r in keyword_results["results"]:
        if r["id"] in all_results:
            all_results[r["id"]]["match_type"] = "hybrid"
        else:
            r["match_type"] = "keyword"
            all_results[r["id"]] = r

    return {"results": list(all_results.values())[:limit]}

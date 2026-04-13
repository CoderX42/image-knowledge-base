from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.image import Image
from app.services.image_processor import image_processor
from app.services.folder_sync import folder_sync_service
import os
import uuid
import json
from pathlib import Path
from datetime import datetime

router = APIRouter(prefix="/api/images", tags=["images"])

UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


async def process_image_task(image_path: str, db: AsyncSession):
    image_id = str(uuid.uuid4())

    # Create thumbnail
    thumb_dir = UPLOAD_DIR / "thumbnails"
    thumb_dir.mkdir(exist_ok=True)
    thumb_path = thumb_dir / f"{image_id}.jpg"
    image_processor.create_thumbnail(image_path, str(thumb_path))

    # Process image (CLIP, OCR, classification)
    result = image_processor.process_image(image_path, image_id)

    # Save to database
    image = Image(
        id=image_id,
        filename=f"{image_id}.jpg",
        original_filename=Path(image_path).name,
        file_path=image_path,
        thumbnail_path=str(thumb_path),
        file_size=result["metadata"]["size"],
        mime_type="image/jpeg",
        width=result["metadata"]["width"],
        height=result["metadata"]["height"],
        clip_vector_id=result["clip_vector_id"],
        ocr_text=result["ocr_text"],
        ai_tags=json.dumps(result["ai_tags"]),
        ai_description=result["ai_description"],
        source_type="upload",
        indexed_at=datetime.utcnow()
    )
    db.add(image)
    await db.commit()
    return image_id


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    image_id = str(uuid.uuid4())
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{image_id}.{ext}"
    filepath = UPLOAD_DIR / filename

    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    # Process in background (sync for now)
    await process_image_task(str(filepath), db)

    return {"image_id": image_id, "filename": filename}


@router.post("/upload/batch")
async def upload_images(
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db)
):
    results = []
    for file in files:
        try:
            if not file.content_type.startswith("image/"):
                continue
            image_id = str(uuid.uuid4())
            ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
            filename = f"{image_id}.{ext}"
            filepath = UPLOAD_DIR / filename

            with open(filepath, "wb") as f:
                content = await file.read()
                f.write(content)

            await process_image_task(str(filepath), db)
            results.append({"image_id": image_id, "filename": filename})
        except Exception as e:
            results.append({"error": str(e), "filename": file.filename})

    return {"uploaded": results}


@router.get("/{image_id}")
async def get_image(image_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(Image).where(Image.id == image_id))
    image = result.scalar_one_or_none()

    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    return {
        "id": image.id,
        "filename": image.filename,
        "file_path": image.file_path,
        "thumbnail_path": image.thumbnail_path,
        "width": image.width,
        "height": image.height,
        "ai_tags": json.loads(image.ai_tags) if image.ai_tags else [],
        "ocr_text": image.ocr_text,
        "ai_description": image.ai_description,
        "source_type": image.source_type,
        "created_at": image.created_at.isoformat() if image.created_at else None
    }


@router.get("/")
async def list_images(
    skip: int = 0,
    limit: int = 20,
    source_type: str = None,
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import select

    query = select(Image)
    if source_type:
        query = query.where(Image.source_type == source_type)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    images = result.scalars().all()

    return [
        {
            "id": img.id,
            "filename": img.filename,
            "thumbnail_path": img.thumbnail_path,
            "ai_tags": json.loads(img.ai_tags) if img.ai_tags else [],
            "created_at": img.created_at.isoformat() if img.created_at else None
        }
        for img in images
    ]


@router.delete("/{image_id}")
async def delete_image(image_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(Image).where(Image.id == image_id))
    image = result.scalar_one_or_none()

    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    await db.delete(image)
    await db.commit()

    # Delete files
    if os.path.exists(image.file_path):
        os.remove(image.file_path)
    if image.thumbnail_path and os.path.exists(image.thumbnail_path):
        os.remove(image.thumbnail_path)

    return {"deleted": image_id}


@router.get("/by-tag/{tag}")
async def get_images_by_tag(
    tag: str,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import select

    query = select(Image).where(Image.ai_tags.ilike(f"%{tag}%")).limit(limit)
    result = await db.execute(query)
    images = result.scalars().all()

    return [
        {
            "id": img.id,
            "filename": img.filename,
            "thumbnail_path": img.thumbnail_path,
            "ai_tags": json.loads(img.ai_tags) if img.ai_tags else [],
        }
        for img in images
    ]
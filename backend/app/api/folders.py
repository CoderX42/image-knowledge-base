from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.folder import Folder
from app.services.folder_sync import folder_sync_service
from app.api.images import process_image_task
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/api/folder", tags=["folders"])


class FolderCreate(BaseModel):
    name: str
    path: str
    scan_interval: int = 300


@router.post("/sync")
async def sync_folder(
    folder_id: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Folder).where(Folder.id == folder_id))
    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    images = folder_sync_service.scan_folder(folder.path)

    processed = []
    for image_path in images:
        try:
            image_id = await process_image_task(image_path, db)
            processed.append({"path": image_path, "image_id": image_id})
        except Exception as e:
            processed.append({"path": image_path, "error": str(e)})

    return {"folder": folder.name, "found": len(images), "processed": len(processed)}


@router.post("/watch")
async def start_watching(
    folder_id: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Folder).where(Folder.id == folder_id))
    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    async def on_new_image(image_path: str):
        await process_image_task(image_path, db)

    folder_sync_service.start_watching(folder.path, on_new_image)

    return {"status": "watching", "folder": folder.name, "path": folder.path}


@router.post("/unwatch")
async def stop_watching(folder_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Folder).where(Folder.id == folder_id))
    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    folder_sync_service.stop_watching(folder.path)
    return {"status": "stopped", "folder": folder.name}


@router.post("/")
async def create_folder(
    request: FolderCreate,
    db: AsyncSession = Depends(get_db)
):
    folder = Folder(
        name=request.name,
        path=request.path,
        scan_interval=request.scan_interval
    )
    db.add(folder)
    await db.commit()
    await db.refresh(folder)
    return {"id": folder.id, "name": folder.name, "path": folder.path}


@router.get("/")
async def list_folders(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Folder))
    folders = result.scalars().all()
    return [
        {
            "id": f.id,
            "name": f.name,
            "path": f.path,
            "is_active": f.is_active,
            "last_scanned_at": f.last_scanned_at.isoformat() if f.last_scanned_at else None
        }
        for f in folders
    ]


@router.delete("/{folder_id}")
async def delete_folder(folder_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Folder).where(Folder.id == folder_id))
    folder = result.scalar_one_or_none()

    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    folder_sync_service.stop_watching(folder.path)
    await db.delete(folder)
    await db.commit()
    return {"deleted": folder_id}

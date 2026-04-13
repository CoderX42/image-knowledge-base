import os
import hashlib
import json
from PIL import Image
from pathlib import Path
from typing import Optional, Tuple
import qdrant_client
from app.core.config import settings
from app.core.vector_db import qdrant_client as qdrant
from app.services.clip_service import clip_service
from app.services.classifier import classifier_service
from app.services.ocr_service import ocr_service


class ImageProcessor:
    THUMBNAIL_SIZE = (256, 256)
    MEDIUM_SIZE = (1024, 1024)

    def __init__(self):
        self.clip = clip_service
        self.classifier = classifier_service
        self.ocr = ocr_service

    def compute_dhash(self, image_path: str) -> str:
        image = Image.open(image_path)
        image = image.convert("L").resize((8, 8), Image.Resampling.LANCZOS)
        pixels = list(image.getdata())
        diff = []
        for row in range(7):
            for col in range(7):
                left = pixels[row * 8 + col]
                right = pixels[row * 8 + col + 1]
                diff.append(left > right)
        hash_str = "".join(["1" if d else "0" for d in diff])
        return hex(int(hash_str, 2))[2:]

    def create_thumbnail(self, image_path: str, output_path: str, size: Tuple[int, int] = None) -> str:
        size = size or self.THUMBNAIL_SIZE
        image = Image.open(image_path)
        image.thumbnail(size, Image.Resampling.LANCZOS)
        image.save(output_path, "JPEG", quality=85)
        return output_path

    def get_image_metadata(self, image_path: str) -> dict:
        image = Image.open(image_path)
        return {
            "width": image.width,
            "height": image.height,
            "format": image.format,
            "mode": image.mode,
            "size": os.path.getsize(image_path)
        }

    def process_image(self, image_path: str, image_id: str) -> dict:
        image = Image.open(image_path)
        metadata = self.get_image_metadata(image_path)

        ocr_text = self.ocr.extract_text(image)
        tags = self.classifier.extract_tags(image)
        classifications = self.classifier.classify(image)
        clip_vector = self.clip.encode_image(image)

        qdrant.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=[{
                "id": image_id,
                "vector": clip_vector.tolist(),
                "payload": {
                    "image_id": image_id,
                    "tags": tags,
                    "ocr_text": ocr_text
                }
            }]
        )

        return {
            "ocr_text": ocr_text,
            "ai_tags": tags,
            "ai_description": classifications[0]["label"] if classifications else None,
            "clip_vector_id": image_id,
            "metadata": metadata
        }


image_processor = ImageProcessor()

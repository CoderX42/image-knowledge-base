import os
import httpx
import hashlib
from PIL import Image
from io import BytesIO
from typing import List, Optional, Set
from pathlib import Path
from urllib.parse import urlparse
from app.core.config import settings


class CrawlerService:
    def __init__(self):
        self.session = None
        self.visited_hashes: Set[str] = set()

    async def get_client(self):
        if self.session is None:
            self.session = httpx.AsyncClient(
                headers={"User-Agent": settings.CRAWLER_USER_AGENT},
                timeout=30.0
            )
        return self.session

    def compute_url_hash(self, url: str) -> str:
        return hashlib.md5(url.encode()).hexdigest()

    async def download_image(self, url: str) -> Optional[bytes]:
        client = await self.get_client()
        try:
            response = await client.get(url)
            response.raise_for_status()
            return response.content
        except Exception:
            return None

    async def crawl_page(self, url: str, max_images: int = 20) -> List[str]:
        client = await self.get_client()
        image_urls = []

        try:
            response = await client.get(url)
            response.raise_for_status()
            html = response.text

            import re
            img_pattern = re.compile(r'<img[^>]+src="([^"]+\.(?:jpg|jpeg|png|gif|webp))"')
            matches = img_pattern.findall(html)

            for match in matches[:max_images]:
                if not match.startswith("http"):
                    parsed = urlparse(url)
                    match = f"{parsed.scheme}://{parsed.netloc}{match}"
                image_urls.append(match)

        except Exception:
            pass

        return image_urls

    def is_duplicate(self, image_data: bytes) -> bool:
        img_hash = hashlib.md5(image_data).hexdigest()
        if img_hash in self.visited_hashes:
            return True
        self.visited_hashes.add(img_hash)
        return False

    async def crawl_and_save(self, url: str, output_dir: str, max_images: int = 20) -> List[str]:
        image_urls = await self.crawl_page(url, max_images)
        saved_paths = []
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for i, url in enumerate(image_urls):
            data = await self.download_image(url)
            if data and not self.is_duplicate(data):
                ext = url.split(".")[-1].split("?")[0][:4]
                if ext.lower() not in ["jpg", "jpeg", "png", "gif", "webp"]:
                    ext = "jpg"

                filename = f"crawl_{hashlib.md5(url.encode()).hexdigest()[:12]}.{ext}"
                filepath = output_path / filename

                with open(filepath, "wb") as f:
                    f.write(data)
                saved_paths.append(str(filepath))

        return saved_paths


crawler_service = CrawlerService()

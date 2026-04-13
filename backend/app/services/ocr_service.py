from paddleocr import PaddleOCR
from PIL import Image
import numpy as np
from typing import List


class OCRService:
    def __init__(self):
        self.ocr = None

    def load_model(self):
        if self.ocr is None:
            self.ocr = PaddleOCR(
                use_angle_cls=True,
                lang='en',
                use_gpu=torch.cuda.is_available() if 'torch' in dir() else False
            )
        return self

    def extract_text(self, image: Image.Image) -> str:
        self.load_model()
        if isinstance(image, Image.Image):
            image_array = np.array(image)
        else:
            image_array = image

        result = self.ocr.ocr(image_array, cls=True)

        if not result or not result[0]:
            return ""

        texts = []
        for line in result[0]:
            if line and len(line) >= 2:
                texts.append(line[1][0])

        return " ".join(texts)

    def extract_text_with_boxes(self, image: Image.Image) -> List[dict]:
        self.load_model()
        if isinstance(image, Image.Image):
            image_array = np.array(image)
        else:
            image_array = image

        result = self.ocr.ocr(image_array, cls=True)

        if not result or not result[0]:
            return []

        items = []
        for line in result[0]:
            if line and len(line) >= 2:
                items.append({
                    "text": line[1][0],
                    "confidence": line[1][1],
                    "bbox": line[0]
                })
        return items


ocr_service = OCRService()

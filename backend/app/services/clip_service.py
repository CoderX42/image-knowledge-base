import torch
from PIL import Image as PILImage
from transformers import CLIPProcessor, CLIPModel
from app.core.config import settings
import numpy as np
from typing import List, Union
import os


class CLIPService:
    def __init__(self):
        self.model = None
        self.processor = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def load_model(self):
        if self.model is None:
            model_path = f"./models/clip-{settings.CLIP_MODEL_NAME.replace('/', '-')}"
            if os.path.exists(model_path):
                self.processor = CLIPProcessor.from_pretrained(model_path)
                self.model = CLIPModel.from_pretrained(model_path)
            else:
                self.processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL_NAME)
                self.model = CLIPModel.from_pretrained(settings.CLIP_MODEL_NAME)
            self.model.to(self.device)
            self.model.eval()
        return self

    def encode_image(self, image: Union[PILImage.Image, str]) -> np.ndarray:
        self.load_model()
        if isinstance(image, str):
            image = PILImage.open(image).convert("RGB")
        elif image.mode != "RGB":
            image = image.convert("RGB")

        inputs = self.processor(images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            image_features = self.model.get_image_features(**inputs)

        return image_features.cpu().numpy().flatten()

    def encode_text(self, text: str) -> np.ndarray:
        self.load_model()
        inputs = self.processor(text=text, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            text_features = self.model.get_text_features(**inputs)

        return text_features.cpu().numpy().flatten()

    def search_similar(self, query: str, image_vectors: List[np.ndarray], top_k: int = 5) -> List[int]:
        query_vector = self.encode_text(query)
        similarities = []

        for idx, vec in enumerate(image_vectors):
            sim = np.dot(query_vector, vec) / (np.linalg.norm(query_vector) * np.linalg.norm(vec))
            similarities.append((idx, sim))

        similarities.sort(key=lambda x: x[1], reverse=True)
        return [idx for idx, _ in similarities[:top_k]]


clip_service = CLIPService()

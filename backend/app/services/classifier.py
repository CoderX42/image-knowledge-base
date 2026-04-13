import torch
from transformers import pipeline
from typing import List
import numpy as np


class ClassifierService:
    def __init__(self):
        self.classifier = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def load_model(self):
        if self.classifier is None:
            self.classifier = pipeline(
                "image-classification",
                model="google/vit-base-patch16-224",
                device=self.device
            )
        return self

    def classify(self, image) -> List[dict]:
        self.load_model()
        results = self.classifier(image)
        return [
            {"label": r["label"], "score": r["score"]}
            for r in results[:5]
        ]

    def extract_tags(self, image, top_k: int = 10) -> List[str]:
        classifications = self.classify(image)
        tags = []
        for c in classifications[:top_k]:
            label = c["label"].lower().replace("_", " ").replace("-", " ")
            tags.append(label)
        return tags


classifier_service = ClassifierService()

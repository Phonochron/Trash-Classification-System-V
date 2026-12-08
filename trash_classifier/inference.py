"""Predict image categories without presenting scores as calibrated confidence."""

import torch
from PIL import Image

from .data import CLASSES, preprocess_image
from .model import load_model


class Predictor:
    def __init__(self, checkpoint_path, device="cpu"):
        self.device = torch.device(device)
        self.model, _ = load_model(checkpoint_path, self.device)

    def predict(self, image):
        if not isinstance(image, Image.Image):
            raise TypeError("Gunakan gambar PIL yang sudah dibuka.")
        tensor = preprocess_image(image).unsqueeze(0).to(self.device)
        with torch.inference_mode():
            probabilities = self.model(tensor).softmax(dim=1)[0].cpu()
        if not torch.isfinite(probabilities).all():
            raise ValueError("Model menghasilkan skor yang tidak valid.")
        order = probabilities.argsort(descending=True).tolist()
        return [
            {"class_name": CLASSES[i], "score": float(probabilities[i])} for i in order
        ]

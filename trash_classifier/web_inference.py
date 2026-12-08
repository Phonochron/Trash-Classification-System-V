"""Lightweight inference for the web application."""

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

CLASSES = ("cardboard", "glass", "metal", "paper", "plastic", "trash")


def preprocess_image(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    width, height = image.size
    if width <= height:
        size = (256, int(256 * height / width))
    else:
        size = (int(256 * width / height), 256)
    image = image.resize(size, Image.Resampling.BILINEAR)
    left, top = round((size[0] - 224) / 2), round((size[1] - 224) / 2)
    image = image.crop((left, top, left + 224, top + 224))
    pixels = np.asarray(image, dtype=np.float32) / 255.0
    pixels = (pixels - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array([0.229, 0.224, 0.225], dtype=np.float32)
    return np.transpose(pixels, (2, 0, 1))[None, ...]


class Predictor:
    def __init__(self, model_path):
        self.session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])

    def predict(self, image):
        if not isinstance(image, Image.Image):
            raise TypeError("Gunakan gambar PIL yang sudah dibuka.")
        logits = self.session.run(None, {"image": preprocess_image(image)})[0][0]
        if not np.isfinite(logits).all():
            raise ValueError("Model menghasilkan skor yang tidak valid.")
        scores = np.exp(logits - np.max(logits))
        scores /= scores.sum()
        return [{"class_name": CLASSES[i], "score": float(scores[i])} for i in np.argsort(-scores)]

"""Measure internal calibration; do not treat it as field validation."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from trash_classifier.web_inference import CLASSES, preprocess_image

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "reports/reviewed_split/manifest.csv"
MODEL = ROOT / "model_artifacts/mobilenet_v3_small.onnx"
OUTPUT = ROOT / "reports/calibration-metrics.json"


def probabilities(logits, temperature):
    values = logits / temperature
    values = values - values.max(axis=1, keepdims=True)
    values = np.exp(values)
    return values / values.sum(axis=1, keepdims=True)


def metrics(logits, labels, temperature):
    probs = probabilities(logits, temperature)
    confidence = probs.max(axis=1)
    correct = probs.argmax(axis=1) == labels
    ece = 0.0
    bins = []
    for i in range(10):
        selected = (confidence >= i / 10) & (confidence < (i + 1) / 10 if i < 9 else confidence <= 1)
        count = int(selected.sum())
        if count:
            accuracy = float(correct[selected].mean())
            mean_confidence = float(confidence[selected].mean())
            ece += count / len(labels) * abs(accuracy - mean_confidence)
            bins.append({"lower": i / 10, "upper": (i + 1) / 10, "count": count, "accuracy": accuracy, "confidence": mean_confidence})
    return {"samples": len(labels), "accuracy": float(correct.mean()), "nll": float(-np.log(np.clip(probs[np.arange(len(labels)), labels], 1e-12, 1)).mean()), "ece_10_bins": ece, "mean_confidence": float(confidence.mean()), "wrong_above_90_percent": int(((~correct) & (confidence >= 0.9)).sum()), "bins": bins}


def main():
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(MODEL), sess_options=options, providers=["CPUExecutionProvider"])
    data = {name: ([], []) for name in ("validation", "test")}
    with MANIFEST.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["split"] not in data:
                continue
            path = (ROOT / row["path"]).resolve()
            if not path.is_relative_to(ROOT) or hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError("Dataset tidak cocok dengan manifest")
            with Image.open(path) as image:
                logits = session.run(None, {"image": preprocess_image(image)})[0][0]
            data[row["split"]][0].append(logits)
            data[row["split"]][1].append(CLASSES.index(row["label"]))
    data = {name: (np.asarray(logits), np.asarray(labels)) for name, (logits, labels) in data.items()}
    val_logits, val_labels = data["validation"]
    candidates = np.exp(np.linspace(np.log(0.2), np.log(5), 321))
    temperature = float(min(candidates, key=lambda t: metrics(val_logits, val_labels, t)["nll"]))
    result = {"manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(), "model_sha256": hashlib.sha256(MODEL.read_bytes()).hexdigest(), "method": "temperature chosen by validation NLL on a fixed log-spaced grid; ECE uses 10 equal-width confidence bins", "temperature": temperature, "splits": {name: {"uncalibrated": metrics(logits, labels, 1), "temperature_scaled": metrics(logits, labels, temperature)} for name, (logits, labels) in data.items()}, "note": "Internal data only. Test split was partially seen in data review. No field validation; calibration is not applied to the app."}
    with OUTPUT.open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

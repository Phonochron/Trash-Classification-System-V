"""Train a MobileNetV3 classifier using the reviewed manifest."""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torchvision
from PIL import __version__ as pillow_version
from sklearn.metrics import f1_score
from torch import nn
from torch.utils.data import DataLoader, Subset

from .data import CLASSES, ImageDataset, load_manifest
from .model import create_model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--device", default="cpu")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Use 32 train and 32 validation images; no pretrained weights.",
    )
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1:
        parser.error("epochs and batch-size must be positive")
    if args.output_dir.exists():
        raise FileExistsError(f"Output directory already exists: {args.output_dir}")
    rows = load_manifest(args.root, args.manifest)
    train = ImageDataset(args.root, rows, "train")
    validation = ImageDataset(args.root, rows, "validation")
    counts = Counter(row["label"] for row in train.rows)
    if set(counts) != set(CLASSES):
        raise ValueError("Data training harus mencakup seluruh kelas.")
    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    torch.set_num_threads(4)
    device = torch.device(args.device)
    train_data = Subset(train, range(min(32, len(train)))) if args.smoke else train
    val_data = (
        Subset(validation, range(min(32, len(validation))))
        if args.smoke
        else validation
    )
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_data, batch_size=args.batch_size)
    model = create_model(pretrained=not args.smoke)
    for parameter in model.features.parameters():
        parameter.requires_grad = False
    model.to(device)
    weights = torch.tensor(
        [len(train) / (len(CLASSES) * counts[c]) for c in CLASSES], device=device
    )
    criterion = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(
        model.classifier.parameters(), lr=0.001, weight_decay=0.0001
    )
    args.output_dir.mkdir(parents=True, exist_ok=False)
    best = -1.0
    history = []
    for epoch in range(1, args.epochs + 1):
        model.train()
        model.features.eval()
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
        model.eval()
        truth, prediction = [], []
        with torch.inference_mode():
            for images, labels in val_loader:
                truth.extend(labels.tolist())
                prediction.extend(model(images.to(device)).argmax(1).cpu().tolist())
        score = f1_score(
            truth,
            prediction,
            labels=list(range(len(CLASSES))),
            average="macro",
            zero_division=0,
        )
        history.append({"epoch": epoch, "validation_macro_f1": score})
        print(json.dumps(history[-1]), flush=True)
        if score > best:
            best = score
            torch.save(
                {
                    "state_dict": model.state_dict(),
                    "classes": list(CLASSES),
                    "epoch": epoch,
                },
                args.output_dir / "model.pt",
            )
    metadata = {
        "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
        "seed": 42,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "smoke": args.smoke,
        "pretrained": not args.smoke,
        "device": str(device),
        "train_samples": len(train_data),
        "validation_samples": len(val_data),
        "architecture": "mobilenet_v3_small",
        "classes": list(CLASSES),
        "preprocessing": "EXIF transpose, RGB, resize 256, center crop 224, ImageNet normalization",
        "augmentation": "random horizontal flip (train only)",
        "optimizer": "AdamW",
        "learning_rate": 0.001,
        "weight_decay": 0.0001,
        "checkpoint_sha256": hashlib.sha256(
            (args.output_dir / "model.pt").read_bytes()
        ).hexdigest(),
        "torch_version": str(torch.__version__),
        "torchvision_version": str(torchvision.__version__),
        "numpy_version": np.__version__,
        "pillow_version": pillow_version,
        "history": history,
    }
    (args.output_dir / "training.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()

"""Evaluate a checkpoint on a manifest split and write a new report."""

import argparse
import hashlib
import json
from pathlib import Path

import torch
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from torch.utils.data import DataLoader

from .data import CLASSES, ImageDataset, load_manifest
from .model import load_model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--split", choices=("validation", "test"), default="validation")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Report already exists: {args.output}")
    rows = load_manifest(args.root, args.manifest)
    dataset = ImageDataset(args.root, rows, args.split)
    torch.set_num_threads(4)
    model, checkpoint = load_model(args.checkpoint, args.device)
    truth, prediction = [], []
    with torch.inference_mode():
        for images, labels in DataLoader(dataset, batch_size=64):
            truth.extend(labels.tolist())
            prediction.extend(model(images.to(args.device)).argmax(1).cpu().tolist())
    indices = list(range(len(CLASSES)))
    report = {
        "split": args.split,
        "samples": len(dataset),
        "accuracy": accuracy_score(truth, prediction),
        "macro_f1": f1_score(
            truth, prediction, labels=indices, average="macro", zero_division=0
        ),
        "classification_report": classification_report(
            truth,
            prediction,
            labels=indices,
            target_names=CLASSES,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            truth, prediction, labels=indices
        ).tolist(),
        "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
        "checkpoint_sha256": hashlib.sha256(args.checkpoint.read_bytes()).hexdigest(),
        "checkpoint_epoch": checkpoint.get("epoch"),
        "note": "Internal split; not an independent field evaluation.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
    print(
        json.dumps(
            {
                "accuracy": report["accuracy"],
                "macro_f1": report["macro_f1"],
                "samples": report["samples"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

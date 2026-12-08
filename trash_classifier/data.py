"""Manifest validation and shared image preprocessing."""

import csv
import hashlib
from pathlib import Path

from PIL import Image, ImageOps
from torch.utils.data import Dataset
from torchvision import transforms

CLASSES = ("cardboard", "glass", "metal", "paper", "plastic", "trash")
SPLITS = {"train", "validation", "test", "excluded_uncertain", "excluded_conflict"}


def image_transform(training=False):
    operations = [transforms.Resize(256), transforms.CenterCrop(224)]
    if training:
        operations.append(transforms.RandomHorizontalFlip())
    return transforms.Compose(
        operations
        + [
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )


def preprocess_image(image, training=False):
    return image_transform(training)(ImageOps.exif_transpose(image).convert("RGB"))


def load_manifest(root, manifest, verify_hashes=True):
    root = Path(root).resolve()
    with Path(manifest).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError("Manifest kosong.")
    paths, groups, hashes = set(), {}, {}
    for row in rows:
        if not {"path", "label", "split", "sha256", "group_id"} <= row.keys():
            raise ValueError("Kolom manifest tidak lengkap.")
        relative = Path(row["path"])
        path = (root / relative).resolve()
        if (
            relative.is_absolute()
            or not path.is_relative_to(root)
            or row["path"] in paths
        ):
            raise ValueError(f"Path tidak valid atau duplikat: {relative}")
        paths.add(row["path"])
        if (
            row["label"] not in CLASSES
            or row["split"] not in SPLITS
            or not row["group_id"]
        ):
            raise ValueError(f"Label, split, atau grup tidak valid: {relative}")
        for mapping, key in ((groups, row["group_id"]), (hashes, row["sha256"])):
            if key in mapping and mapping[key] != row["split"]:
                raise ValueError(f"Grup atau hash melintasi split: {relative}")
            mapping[key] = row["split"]
        if verify_hashes:
            with path.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            if digest != row["sha256"]:
                raise ValueError(f"Hash gambar tidak cocok: {relative}")
    return rows


class ImageDataset(Dataset):
    def __init__(self, root, rows, split):
        if split not in {"train", "validation", "test"}:
            raise ValueError(f"Split tidak didukung: {split}")
        self.root = Path(root)
        self.rows = [row for row in rows if row["split"] == split]
        if not self.rows:
            raise ValueError(f"Split kosong: {split}")
        self.transform = image_transform(training=split == "train")

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(self.root / row["path"]) as image:
            tensor = self.transform(ImageOps.exif_transpose(image).convert("RGB"))
        return tensor, CLASSES.index(row["label"])

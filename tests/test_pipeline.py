import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

import torch
from PIL import Image, ImageOps
from torchvision import transforms

from trash_classifier.data import CLASSES, ImageDataset, load_manifest, preprocess_image
from trash_classifier.inference import Predictor
from trash_classifier.model import create_model, load_model


class PipelineTests(unittest.TestCase):
    def test_preprocessing_matches_benchmark(self):
        image = Image.new("RGB", (80, 120), (30, 110, 230))
        reference = transforms.Compose(
            [
                transforms.Resize(256),
                transforms.CenterCrop(224),
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ]
        )(ImageOps.exif_transpose(image).convert("RGB"))
        torch.testing.assert_close(preprocess_image(image), reference, rtol=0, atol=0)

    def test_manifest_hash_and_leakage_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Image.new("RGB", (12, 14)).save(root / "a.png")
            digest = hashlib.sha256((root / "a.png").read_bytes()).hexdigest()
            manifest = root / "manifest.csv"
            fields = ["path", "label", "split", "sha256", "group_id"]
            row = dict(
                path="a.png",
                label="paper",
                split="validation",
                sha256=digest,
                group_id="g",
            )
            with manifest.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)
            rows = load_manifest(root, manifest)
            self.assertEqual(
                ImageDataset(root, rows, "validation")[0][0].shape, (3, 224, 224)
            )
            (root / "a.png").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Hash"):
                load_manifest(root, manifest)
            with manifest.open("a", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writerow(dict(row, path="b.png", split="train"))
            with self.assertRaisesRegex(ValueError, "melintasi"):
                load_manifest(root, manifest, verify_hashes=False)

    def test_prediction_scores_and_checkpoint_class_order(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.pt"
            torch.save(
                {"state_dict": create_model().state_dict(), "classes": list(CLASSES)},
                path,
            )
            predictor = Predictor(path)
            scores = predictor.predict(Image.new("RGB", (50, 100)))
            self.assertEqual({item["class_name"] for item in scores}, set(CLASSES))
            self.assertAlmostEqual(sum(item["score"] for item in scores), 1.0, places=5)
            self.assertGreaterEqual(scores[0]["score"], scores[-1]["score"])
            with self.assertRaises(TypeError):
                predictor.predict("not an image")
            torch.save({"state_dict": {}, "classes": list(reversed(CLASSES))}, path)
            with self.assertRaisesRegex(ValueError, "Kelas"):
                load_model(path)


if __name__ == "__main__":
    unittest.main()

"""Run a local prediction using a trusted checkpoint and image file."""

import argparse
import json
from pathlib import Path

from PIL import Image

from .inference import Predictor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    predictor = Predictor(args.checkpoint, args.device)
    with Image.open(args.image) as image:
        results = predictor.predict(image)
    print(
        json.dumps(
            {
                "predictions": results,
                "note": "Softmax scores are not calibrated confidence.",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

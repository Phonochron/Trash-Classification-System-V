"""Model creation and validated checkpoint loading."""

from pathlib import Path

import torch
from torch import nn
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

from .data import CLASSES


def create_model(pretrained=False):
    weights = MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
    model = mobilenet_v3_small(weights=weights)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, len(CLASSES))
    return model


def load_model(checkpoint_path, device="cpu"):
    checkpoint_path = Path(checkpoint_path)
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    if (
        not isinstance(checkpoint, dict)
        or tuple(checkpoint.get("classes", ())) != CLASSES
    ):
        raise ValueError("Kelas checkpoint tidak sesuai dengan pipeline.")
    if not isinstance(checkpoint.get("state_dict"), dict):
        raise ValueError("Checkpoint tidak memiliki state_dict yang valid.")
    model = create_model()
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    return model.to(device).eval(), checkpoint

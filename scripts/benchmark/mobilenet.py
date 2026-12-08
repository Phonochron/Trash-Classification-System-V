import os, csv, json, random, time, hashlib
from pathlib import Path
from collections import Counter
import numpy as np, torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
from PIL import Image, ImageOps
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

root = Path(os.environ["TRASH_PROJECT_ROOT"])
manifest = root / "reports/reviewed_split/manifest.csv"
rows = list(csv.DictReader(manifest.open(encoding="utf8")))
classes = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
out = Path("model_artifacts")
out.mkdir(exist_ok=True)
random.seed(42)
np.random.seed(42)
torch.manual_seed(42)
torch.cuda.manual_seed_all(42)
torch.set_num_threads(4)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


class Images(Dataset):
    def __init__(self, split):
        self.rows = [r for r in rows if r["split"] == split]
        ops = [transforms.Resize(256), transforms.CenterCrop(224)]
        if split == "train":
            ops.append(transforms.RandomHorizontalFlip())
        self.tf = transforms.Compose(
            ops
            + [
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ]
        )

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        r = self.rows[i]
        with Image.open(root / r["path"]) as im:
            x = self.tf(ImageOps.exif_transpose(im).convert("RGB"))
        return x, classes.index(r["label"])


train = Images("train")
val = Images("validation")
trainloader = DataLoader(train, batch_size=32, shuffle=True, num_workers=0)
valloader = DataLoader(val, batch_size=64, shuffle=False, num_workers=0)
model = mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.DEFAULT)
for p in model.features.parameters():
    p.requires_grad = False
model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, len(classes))
model.to(device)
counts = Counter(classes.index(r["label"]) for r in train.rows)
weights = torch.tensor(
    [len(train) / (len(classes) * counts[i]) for i in range(6)],
    device=device,
    dtype=torch.float,
)
criterion = nn.CrossEntropyLoss(weight=weights)
optimizer = torch.optim.AdamW(
    model.classifier.parameters(), lr=0.001, weight_decay=0.0001
)
best = -1
history = []
started = time.perf_counter()
print("device", device, flush=True)
for epoch in range(1, 7):
    model.train()
    model.features.eval()
    loss_total = 0
    for x, y in trainloader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        loss = criterion(model(x), y)
        loss.backward()
        optimizer.step()
        loss_total += loss.item() * len(y)
    model.eval()
    pred = []
    truth = []
    with torch.no_grad():
        for x, y in valloader:
            pred.extend(model(x.to(device)).argmax(1).cpu().tolist())
            truth.extend(y.tolist())
    macro = f1_score(truth, pred, average="macro")
    acc = accuracy_score(truth, pred)
    history.append(
        {
            "epoch": epoch,
            "train_loss": loss_total / len(train),
            "val_accuracy": acc,
            "val_macro_f1": macro,
        }
    )
    print(json.dumps(history[-1]), flush=True)
    if macro > best:
        best = macro
        torch.save(
            {"state_dict": model.state_dict(), "classes": classes, "epoch": epoch},
            out / "mobilenet_v3_small.pt",
        )
        best_report = classification_report(
            truth, pred, target_names=classes, output_dict=True, zero_division=0
        )
        best_cm = confusion_matrix(truth, pred, labels=list(range(6))).tolist()
        bestacc = acc
result = {
    "model": "MobileNetV3 Small ImageNet transfer learning",
    "split": "validation",
    "training": "features frozen; classifier trained 6 epochs; best validation macro F1; train horizontal flip and weighted loss",
    "samples": {"train": len(train), "validation": len(val)},
    "accuracy": bestacc,
    "macro_f1": best,
    "classification_report": best_report,
    "confusion_matrix": best_cm,
    "history": history,
    "train_seconds": round(time.perf_counter() - started, 2),
    "artifact_bytes": (out / "mobilenet_v3_small.pt").stat().st_size,
    "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    "device": str(device),
}
(out / "mobilenet_validation.json").write_text(
    json.dumps(result, indent=2), encoding="utf8"
)
print("Complete", flush=True)

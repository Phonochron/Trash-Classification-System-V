import csv, json, hashlib, os, time
from pathlib import Path
import torch, numpy as np
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from torchvision.models import mobilenet_v3_small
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
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
torch.set_num_threads(4)
tf = transforms.Compose(
    [
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


class Images(Dataset):
    def __init__(self, split):
        self.rows = [r for r in rows if r["split"] == split]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        r = self.rows[i]
        with Image.open(root / r["path"]) as im:
            x = tf(ImageOps.exif_transpose(im).convert("RGB"))
        return x, classes.index(r["label"])


ckpt = torch.load(out / "mobilenet_v3_small.pt", map_location="cpu", weights_only=True)
model = mobilenet_v3_small(weights=None)
model.classifier[-1] = torch.nn.Linear(model.classifier[-1].in_features, 6)
model.load_state_dict(ckpt["state_dict"])
model.to(device).eval()
pred = []
truth = []
with torch.no_grad():
    for x, y in DataLoader(Images("test"), batch_size=64, shuffle=False, num_workers=0):
        pred.extend(model(x.to(device)).argmax(1).cpu().tolist())
        truth.extend(y.tolist())
model.to("cpu")
lat = []
ds = Images("validation")
with torch.no_grad():
    x, _ = ds[0]
    model(x.unsqueeze(0))
    for i in range(50):
        t = time.perf_counter()
        x, _ = ds[i]
        model(x.unsqueeze(0))
        lat.append((time.perf_counter() - t) * 1000)
result = {
    "model": "MobileNetV3 Small",
    "split": "internal test (some images inspected during dataset review)",
    "selected_using": "validation macro F1",
    "accuracy": accuracy_score(truth, pred),
    "macro_f1": f1_score(truth, pred, average="macro"),
    "classification_report": classification_report(
        truth, pred, target_names=classes, output_dict=True, zero_division=0
    ),
    "confusion_matrix": confusion_matrix(truth, pred, labels=list(range(6))).tolist(),
    "n_test": len(truth),
    "cpu_latency_ms_p50": float(np.percentile(lat, 50)),
    "cpu_latency_ms_p95": float(np.percentile(lat, 95)),
    "latency_protocol": "50 validation images, one at a time, PIL read and preprocess + inference on local CPU, warm model, 4 threads; not Vercel",
    "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    "best_epoch": ckpt["epoch"],
}
(out / "mobilenet_test.json").write_text(json.dumps(result, indent=2), encoding="utf8")
print(json.dumps(result, indent=2))

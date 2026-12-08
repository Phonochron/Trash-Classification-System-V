import os, sys, csv, json, time, hashlib
from pathlib import Path
from collections import Counter
import numpy as np, cv2, joblib
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

root = Path(os.environ["TRASH_PROJECT_ROOT"])
sys.path.insert(0, str(root))
from research.feature_extraction import extract_features_from_image

cv2.setNumThreads(1)
manifest = root / "reports/reviewed_split/manifest.csv"
rows = list(csv.DictReader(manifest.open(encoding="utf8")))
classes = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
out = Path("model_artifacts")
out.mkdir(exist_ok=True)


def extract(row):
    img = cv2.imread(str(root / row["path"]))
    if img is None:
        raise ValueError("Unable to read " + row["path"])
    return extract_features_from_image(img)


sets = {}
for split in ["train", "validation"]:
    selected = [r for r in rows if r["split"] == split]
    print("Extracting", split, len(selected), flush=True)
    t = time.perf_counter()
    X = np.array(
        joblib.Parallel(n_jobs=4, prefer="threads")(
            joblib.delayed(extract)(r) for r in selected
        ),
        dtype=np.float32,
    )
    y = np.array([classes.index(r["label"]) for r in selected], dtype=np.int32)
    print(
        split,
        "shape",
        X.shape,
        "seconds",
        round(time.perf_counter() - t, 1),
        flush=True,
    )
    sets[split] = (X, y)
X, y = sets["train"]
Xv, yv = sets["validation"]
t = time.perf_counter()
m = XGBClassifier(
    n_estimators=80,
    max_depth=5,
    learning_rate=0.035,
    subsample=0.85,
    colsample_bytree=0.75,
    min_child_weight=2,
    gamma=0.10,
    reg_lambda=2,
    reg_alpha=0.12,
    objective="multi:softprob",
    num_class=6,
    eval_metric="mlogloss",
    tree_method="hist",
    max_bin=128,
    n_jobs=4,
    random_state=42,
)
m.fit(X, y, sample_weight=compute_sample_weight(class_weight="balanced", y=y))
elapsed = time.perf_counter() - t
pred = m.predict(Xv)
p = out / "baseline_xgboost.joblib"
joblib.dump({"model": m, "classes": classes}, p)
res = {
    "model": "HOG + color + LBP + shape / XGBoost",
    "split": "validation",
    "training": "unaugmented; class-balanced sample weights; 80 estimators, max_bin 128 (reduced from original 450 and 256)",
    "samples": {"train": len(y), "validation": len(yv)},
    "accuracy": accuracy_score(yv, pred),
    "macro_f1": f1_score(yv, pred, average="macro"),
    "classification_report": classification_report(
        yv, pred, target_names=classes, output_dict=True, zero_division=0
    ),
    "confusion_matrix": confusion_matrix(yv, pred, labels=list(range(6))).tolist(),
    "train_seconds": round(elapsed, 2),
    "artifact_bytes": p.stat().st_size,
    "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
}
(out / "baseline_validation.json").write_text(
    json.dumps(res, indent=2), encoding="utf8"
)
print(json.dumps(res, indent=2), flush=True)

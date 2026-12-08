import os, sys, csv, time, json
from pathlib import Path
import numpy as np, cv2, joblib

root = Path(os.environ["TRASH_PROJECT_ROOT"])
sys.path.insert(0, str(root))
from research.feature_extraction import extract_features_from_image

cv2.setNumThreads(1)
model = joblib.load("model_artifacts/baseline_xgboost.joblib")["model"]
rows = [
    r
    for r in csv.DictReader(
        (root / "reports/reviewed_split/manifest.csv").open(encoding="utf8")
    )
    if r["split"] == "validation"
]


def run(r):
    im = cv2.imread(str(root / r["path"]))
    f = extract_features_from_image(im)
    return model.predict_proba(f.reshape(1, -1))


run(rows[0])
times = []
for r in rows[:50]:
    t = time.perf_counter()
    run(r)
    times.append((time.perf_counter() - t) * 1000)
res = {
    "model": "XGBoost manual features",
    "cpu_latency_ms_p50": float(np.percentile(times, 50)),
    "cpu_latency_ms_p95": float(np.percentile(times, 95)),
    "protocol": "50 validation images, single image file read + preprocessing/features + predict_proba; warm model; local CPU, not Vercel; no test-time augmentation",
}
Path("model_artifacts/baseline_latency.json").write_text(
    json.dumps(res, indent=2), encoding="utf8"
)
print(json.dumps(res, indent=2))

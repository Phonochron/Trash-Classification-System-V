import csv, json, hashlib
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

root = Path(__file__).resolve().parent.parent
src = root / "reports/initial_split/manifest.csv"
out = root / "reports/exact_duplicate_split"
out.mkdir(exist_ok=True)
with src.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len({r["path"] for r in rows}) == len(rows)
byhash = defaultdict(list)
for i, r in enumerate(rows):
    byhash[r["sha256"]].append(i)
for digest, ids in byhash.items():
    conflict = len({rows[i]["label"] for i in ids}) > 1
    for i in ids:
        rows[i]["group_id"] = digest
        rows[i]["split"] = "excluded_conflict" if conflict else ""
ids = [i for i, r in enumerate(rows) if not r["split"]]
y = np.array([rows[i]["label"] for i in ids])
group = np.array([rows[i]["group_id"] for i in ids])
X = np.zeros(len(ids))
rest, test = next(
    StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42).split(X, y, group)
)
train, val = next(
    StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=42).split(
        X[rest], y[rest], group[rest]
    )
)
for indexes, name in [
    (rest[train], "train"),
    (rest[val], "validation"),
    (test, "test"),
]:
    for ix in indexes:
        rows[ids[ix]]["split"] = name
assert all(len({rows[i]["split"] for i in group}) == 1 for group in byhash.values())
assert all(
    {r["label"] for r in rows if r["split"] == s}
    == {"cardboard", "glass", "metal", "paper", "plastic", "trash"}
    for s in ("train", "validation", "test")
)
with (out / "manifest.csv").open("w", encoding="utf8", newline="") as f:
    w = csv.DictWriter(
        f,
        fieldnames=[
            "path",
            "source_label",
            "label",
            "sha256",
            "dhash",
            "group_id",
            "split",
        ],
    )
    w.writeheader()
    w.writerows(rows)
summary = {
    "method": "SHA-256 exact duplicates only; no near-duplicate guarantee",
    "seed": 42,
    "input_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
    "counts": {
        s: dict(Counter(r["label"] for r in rows if r["split"] == s))
        for s in ("train", "validation", "test", "excluded_conflict")
    },
    "excluded_exact_conflict_groups": sum(
        len({rows[i]["label"] for i in ids}) > 1 for ids in byhash.values()
    ),
}
(out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
print(json.dumps(summary, indent=2))

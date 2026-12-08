import csv, json, hashlib
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

root = Path(__file__).resolve().parent.parent
source = root / "reports/exact_duplicate_split/manifest.csv"
review = root / "reports/reviewed_split/review_decisions.csv"
out = root / "reports/reviewed_split"
with source.open(encoding="utf8", newline="") as f:
    rows = list(csv.DictReader(f))
with review.open(encoding="utf8", newline="") as f:
    decisions = list(csv.DictReader(f))
by_path = {r["path"]: i for i, r in enumerate(rows)}
assert len(by_path) == len(rows) and len({r["path"] for r in decisions}) == len(
    decisions
)
assert all(
    r["path"] in by_path and rows[by_path[r["path"]]]["label"] == r["label"]
    for r in decisions
)
parent = list(range(len(rows)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    a, b = find(a), find(b)
    if a != b:
        parent[b] = a


hashes = defaultdict(list)
reviewed = defaultdict(list)
for i, r in enumerate(rows):
    hashes[r["sha256"]].append(i)
for indices in hashes.values():
    for i in indices[1:]:
        union(indices[0], i)
for d in decisions:
    reviewed[d["review_group"]].append(d)
for group in reviewed.values():
    assert len({d["decision"] for d in group}) == 1
    if group[0]["decision"] == "same":
        indices = [by_path[d["path"]] for d in group]
        for i in indices[1:]:
            union(indices[0], i)
uncertain = {by_path[d["path"]] for d in decisions if d["decision"] == "uncertain"}
groups = defaultdict(list)
for i in range(len(rows)):
    groups[find(i)].append(i)
for ids in groups.values():
    labels = {rows[i]["label"] for i in ids}
    quarantine = bool(uncertain.intersection(ids))
    conflict = len(labels) > 1
    for i in ids:
        rows[i]["group_id"] = min(rows[x]["sha256"] for x in ids)
        rows[i]["split"] = (
            "excluded_conflict"
            if conflict
            else ("excluded_uncertain" if quarantine else "")
        )
ids = [i for i, r in enumerate(rows) if not r["split"]]
y = np.array([rows[i]["label"] for i in ids])
g = np.array([rows[i]["group_id"] for i in ids])
X = np.zeros(len(ids))
rest, test = next(
    StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42).split(X, y, g)
)
train, val = next(
    StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=42).split(
        X[rest], y[rest], g[rest]
    )
)
for ix, name in [(rest[train], "train"), (rest[val], "validation"), (test, "test")]:
    for j in ix:
        rows[ids[j]]["split"] = name
assert all(len({rows[i]["split"] for i in group}) == 1 for group in groups.values())
assert all(
    {r["label"] for r in rows if r["split"] == s}
    == {"cardboard", "glass", "metal", "paper", "plastic", "trash"}
    for s in ("train", "validation", "test")
)
out.mkdir(exist_ok=True)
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
    "seed": 42,
    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "review_sha256": hashlib.sha256(review.read_bytes()).hexdigest(),
    "counts": {
        s: dict(Counter(r["label"] for r in rows if r["split"] == s))
        for s in (
            "train",
            "validation",
            "test",
            "excluded_uncertain",
            "excluded_conflict",
        )
    },
    "note": "Review limited to 34 cross-split candidate components; does not guarantee all related images were detected.",
}
(out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
print(json.dumps(summary, indent=2))

from pathlib import Path
from collections import Counter, defaultdict
import hashlib, json, os, csv
import numpy as np
from PIL import Image, ImageOps
from sklearn.model_selection import StratifiedGroupKFold

root = Path(
    os.environ.get("TRASH_PROJECT_ROOT", Path(__file__).resolve().parent.parent)
)
source = root / "dataset" / "garbage_classification"
out = Path(os.environ.get("TRASH_SPLIT_OUTPUT", root / "reports" / "initial_split"))
out.mkdir(exist_ok=True)
mapping = {
    "cardboard": "cardboard",
    "brown-glass": "glass",
    "green-glass": "glass",
    "white-glass": "glass",
    "metal": "metal",
    "paper": "paper",
    "plastic": "plastic",
    "trash": "trash",
}
rows = []
for label, target in sorted(mapping.items()):
    for path in sorted((source / label).iterdir()):
        if path.is_file() and path.suffix.lower() in {
            ".jpg",
            ".jpeg",
            ".png",
            ".bmp",
            ".webp",
        }:
            with path.open("rb") as f:
                digest = hashlib.file_digest(f, "sha256").hexdigest()
            with Image.open(path) as image:
                image = (
                    ImageOps.exif_transpose(image)
                    .convert("L")
                    .resize((9, 8), Image.Resampling.LANCZOS)
                )
                a = np.asarray(image)
                bits = (a[:, 1:] > a[:, :-1]).ravel()
                dhash = sum(int(bit) << i for i, bit in enumerate(bits))
            rows.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "source_label": label,
                    "label": target,
                    "sha256": digest,
                    "dhash": f"{dhash:016x}",
                }
            )
parent = list(range(len(rows)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    a = find(a)
    b = find(b)
    if a != b:
        parent[b] = a


# Four 16-bit partitions ensure any pair within Hamming distance <= 3 shares a partition.
buckets = defaultdict(list)
for i, r in enumerate(rows):
    h = int(r["dhash"], 16)
    for part in range(4):
        buckets[(part, (h >> (part * 16)) & 65535)].append(i)
pairs = set()
for members in buckets.values():
    for pos, i in enumerate(members):
        for j in members[pos + 1 :]:
            if (i, j) not in pairs:
                pairs.add((i, j))
                if (
                    int(rows[i]["dhash"], 16) ^ int(rows[j]["dhash"], 16)
                ).bit_count() <= 3:
                    union(i, j)
sha_first = {}
for i, r in enumerate(rows):
    if r["sha256"] in sha_first:
        union(i, sha_first[r["sha256"]])
    else:
        sha_first[r["sha256"]] = i
groups = defaultdict(list)
for i in range(len(rows)):
    groups[find(i)].append(i)
conflicts = {g for g, ids in groups.items() if len({rows[i]["label"] for i in ids}) > 1}
for g, ids in groups.items():
    group_id = min(rows[i]["sha256"] for i in ids)
    for i in ids:
        rows[i]["group_id"] = group_id
        rows[i]["split"] = "excluded_conflict" if g in conflicts else ""
selected = [i for i, r in enumerate(rows) if not r["split"]]
y = np.array([rows[i]["label"] for i in selected])
group = np.array([rows[i]["group_id"] for i in selected])
X = np.zeros(len(selected))
sg = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
rest, test = next(sg.split(X, y, group))
sg2 = StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=42)
train_local, val_local = next(sg2.split(X[rest], y[rest], group[rest]))
for indexes, name in [
    (rest[train_local], "train"),
    (rest[val_local], "validation"),
    (test, "test"),
]:
    for ix in indexes:
        rows[selected[ix]]["split"] = name
assert len(rows) == len({r["path"] for r in rows})
assert all(len({rows[i]["split"] for i in ids}) == 1 for ids in groups.values())
assert all(
    {r["label"] for r in rows if r["split"] == s} == set(mapping.values())
    for s in ("train", "validation", "test")
)
with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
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
    "threshold_dhash": 3,
    "raw_root": "dataset/garbage_classification",
    "mapping": mapping,
    "class_counts": {
        s: dict(Counter(r["label"] for r in rows if r["split"] == s))
        for s in ("train", "validation", "test", "excluded_conflict")
    },
    "groups": len(groups),
    "conflict_groups": len(conflicts),
    "candidate_pairs": len(pairs),
    "near_duplicate_method": "64-bit difference hash; Hamming <= 3; connected components; exact hashes always joined",
    "limits": "heuristic may miss duplicates or group dissimilar images; conflicting target labels excluded pending review",
}
(out / "summary.json").write_text(
    json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
)
print(json.dumps(summary, indent=2))

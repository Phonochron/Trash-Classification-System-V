import csv, hashlib, concurrent.futures, json, time, os
from pathlib import Path

root = Path(os.environ.get("TRASH_PROJECT_ROOT", Path(__file__).resolve().parents[2]))
p = root / "reports/reviewed_split/manifest.csv"
rows = list(csv.DictReader(p.open(encoding="utf8")))


def check(r):
    path = root / r["path"]
    try:
        with path.open("rb") as f:
            h = hashlib.file_digest(f, "sha256").hexdigest()
        return None if h == r["sha256"] else (r["path"], "mismatch")
    except OSError as e:
        return (r["path"], str(e))


t = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    errors = [x for x in pool.map(check, rows) if x]
print(
    json.dumps(
        {
            "manifest_sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "files_checked": len(rows),
            "errors": errors,
            "elapsed_seconds": round(time.time() - t, 2),
        },
        indent=2,
    )
)

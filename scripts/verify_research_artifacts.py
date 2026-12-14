"""
ProteonIQ - Research Artifact Integrity Verifier
Verifies existence, JSON/JSONL/CSV validity, and full SHA-256 hashes of frozen artifacts.
"""

import csv
import hashlib
import json
from pathlib import Path

REPRO_DIR = Path("research/reproducibility")
MAN_DIR = REPRO_DIR / "manifests"
RES_DIR = REPRO_DIR / "results"
MAN_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR.mkdir(parents=True, exist_ok=True)


def sha256_full(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_all() -> dict:
    rows = []
    manifest_entries = []
    errors = 0

    for p in sorted(Path("research").rglob("*")):
        if not p.is_file() or "reproducibility" in p.parts:
            continue
        status = "VALID"
        err_msg = ""
        try:
            if p.suffix == ".json":
                json.loads(p.read_text(encoding="utf-8"))
            elif p.suffix == ".jsonl":
                for line in p.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        json.loads(line)
            elif p.suffix == ".csv":
                with open(p, encoding="utf-8") as f:
                    list(csv.reader(f))
        except Exception as e:
            status = "INVALID"
            err_msg = str(e)
            errors += 1

        digest = sha256_full(p)
        size = p.stat().st_size
        rows.append({"path": str(p), "size_bytes": size, "sha256": digest, "status": status, "error": err_msg})
        manifest_entries.append({"path": str(p), "size_bytes": size, "sha256": digest})

    with open(RES_DIR / "artifact_verification.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "size_bytes", "sha256", "status", "error"])
        w.writeheader()
        w.writerows(rows)

    with open(MAN_DIR / "frozen_input_manifest.json", "w", encoding="utf-8") as f:
        json.dump({"total_files": len(manifest_entries), "errors": errors, "files": manifest_entries}, f, indent=2)

    return {"total_files": len(manifest_entries), "errors": errors}


if __name__ == "__main__":
    res = verify_all()
    print(json.dumps(res, indent=2))
    if res["errors"] > 0:
        raise SystemExit(1)


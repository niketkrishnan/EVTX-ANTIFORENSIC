#!/usr/bin/env python3
"""
P0-6: Build a corpus manifest (filename, size, sha256, url, licence, commit) for a
directory of EVTX files. Writes to data/manifests/<corpus-name>.csv.

Usage:
    python3 make_manifest.py <corpus_name> <root_dir> <base_url> <licence> <commit_or_tag>

The manifest records provenance only; raw files are never committed to git (Rule 11).
"""
import csv
import hashlib
import sys
from pathlib import Path


def sha256_of(path: Path, bufsize: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(bufsize):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) != 6:
        print(__doc__)
        sys.exit(1)
    corpus_name, root_dir, base_url, licence, commit = sys.argv[1:6]
    root = Path(root_dir)
    files = sorted(root.rglob("*.evtx"))
    out_path = Path(__file__).resolve().parent.parent / "data" / "manifests" / f"{corpus_name}.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["relative_path", "size_bytes", "sha256", "source_url", "license", "commit_or_tag"])
        for p in files:
            rel = p.relative_to(root)
            w.writerow([str(rel), p.stat().st_size, sha256_of(p), base_url, licence, commit])

    print(f"Wrote {len(files)} rows to {out_path}")


if __name__ == "__main__":
    main()

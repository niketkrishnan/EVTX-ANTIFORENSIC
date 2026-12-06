#!/usr/bin/env python3
"""
P0-3 done-when check: 'Fresh clone builds and runs a hello-world parse in a
container.' Run this inside the built Docker image (or the venv) to confirm
the environment works end to end.

    docker build -t evtx-project .
    docker run --rm evtx-project python3 scripts/hello_world_parse.py
"""
import sys
from pathlib import Path

from evtx import PyEvtxParser

SAMPLE = Path("data/evtx-attack-samples")


def main():
    candidates = sorted(SAMPLE.rglob("*.evtx"))
    if not candidates:
        print("No sample .evtx files found under data/evtx-attack-samples -- "
              "clone the Tier-2 corpora first (see docs/CORPORA.md).")
        sys.exit(1)
    target = candidates[0]
    parser = PyEvtxParser(str(target))
    n = 0
    for _ in parser.records():
        n += 1
    print(f"OK: parsed {n} records from {target}")


if __name__ == "__main__":
    main()

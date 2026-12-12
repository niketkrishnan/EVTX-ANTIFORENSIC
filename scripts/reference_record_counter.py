#!/usr/bin/env python3
"""
reference_record_counter.py

Independent, minimal ground-truth counter for EVTX files.

Purpose
-------
Counts EVTX *record* headers directly from the raw bytes, without using
any full-featured EVTX parsing library. This exists specifically so that
"ground truth" for Phase 2 (T-4) does NOT come from any of the four tools
under evaluation (EvtxECmd, the `evtx` Rust crate / evtx_dump, libevtx,
Velociraptor) — using one of those as the baseline would be circular,
since the whole point of the task is to see whether those tools agree
with reality.

What this script does and does NOT do
--------------------------------------
- DOES: scan the file for the EVTX record signature (0x2A2A0000),
  read the declared record size and record number from the header,
  and validate the record by checking that a matching size value is
  repeated at the end of the record (the EVTX format writes the size
  twice per record, at the start and the end, specifically so a
  reader can sanity-check that it found a real record boundary and
  not a coincidental 4-byte match inside event XML/UTF-16 data).
- DOES NOT: parse chunk headers, validate CRCs, decode the binary XML
  template data, or make any claim about whether a record's *content*
  is well-formed. It is a structural record-boundary counter only.

This deliberate minimalism is the point: a ~150-line script with a
single validation rule is far easier to hand-verify for correctness
than relying on any of the full parsers, which is exactly the property
we want in a ground-truth reference.

EVTX record header layout (relevant fields only):
    offset 0  : signature       4 bytes   b'\\x2a\\x2a\\x00\\x00'
    offset 4  : size             4 bytes   uint32 LE
    offset 8  : record_number    8 bytes   uint64 LE
    offset 16 : time_created     8 bytes   uint64 LE (FILETIME)
    ...binary XML...
    offset size-4 : size (copy)  4 bytes   uint32 LE  (must equal offset 4 value)

Usage
-----
    python3 reference_record_counter.py <file1.evtx> [file2.evtx ...] --out reference_counts.json
"""
import argparse
import json
import struct
import sys
from pathlib import Path

SIGNATURE = b"\x2a\x2a\x00\x00"
HEADER_MIN_SIZE = 24  # signature(4) + size(4) + record_number(8) + time_created(8)
# Sanity bounds for a declared record size. EVTX records are rarely larger
# than a few hundred KB in practice; this bound exists only to reject
# obviously-garbage matches (e.g. the 4-byte signature appearing by chance
# inside UTF-16 event text), not to enforce a spec limit.
MAX_PLAUSIBLE_RECORD_SIZE = 10 * 1024 * 1024


def scan_file(path: Path) -> dict:
    data = path.read_bytes()
    file_len = len(data)

    records = []
    truncated_or_rejected = []

    idx = 0
    while True:
        idx = data.find(SIGNATURE, idx)
        if idx == -1:
            break

        # Not enough bytes left even for the fixed header -> can't be a real record here.
        if idx + HEADER_MIN_SIZE > file_len:
            truncated_or_rejected.append({
                "offset": idx,
                "reason": "insufficient bytes remaining for header",
            })
            idx += 1
            continue

        size = struct.unpack_from("<I", data, idx + 4)[0]
        record_number = struct.unpack_from("<Q", data, idx + 8)[0]
        time_created_filetime = struct.unpack_from("<Q", data, idx + 16)[0]

        valid = False
        reason = None

        if size < HEADER_MIN_SIZE or size > MAX_PLAUSIBLE_RECORD_SIZE:
            reason = f"implausible declared size ({size} bytes)"
        elif idx + size > file_len:
            reason = f"declared size ({size}) extends past end of file (truncated record)"
        else:
            # Validate using the trailing size copy EVTX writes at the end of each record.
            trailing_size = struct.unpack_from("<I", data, idx + size - 4)[0]
            if trailing_size != size:
                reason = f"trailing size copy mismatch (header={size}, trailer={trailing_size})"
            else:
                valid = True

        if valid:
            records.append({
                "offset": idx,
                "size": size,
                "record_number": record_number,
                "time_created_filetime": time_created_filetime,
            })
            idx += size  # jump past this validated record, don't re-scan its body
        else:
            truncated_or_rejected.append({
                "offset": idx,
                "declared_size": size,
                "reason": reason,
            })
            idx += 1  # only advance by 1 byte; this may have been a coincidental match

    record_ids = [r["record_number"] for r in records]
    return {
        "file": str(path),
        "file_size_bytes": file_len,
        "valid_record_count": len(records),
        "record_id_range": [min(record_ids), max(record_ids)] if record_ids else None,
        "record_id_count_distinct": len(set(record_ids)),
        "rejected_or_truncated_signature_matches": len(truncated_or_rejected),
        "rejected_details": truncated_or_rejected,
        "records": records,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path, help="EVTX files to scan")
    ap.add_argument("--out", type=Path, default=Path("reference_counts.json"))
    ap.add_argument("--quiet-records", action="store_true",
                     help="Omit the per-record list from JSON output (keep only summary + rejects)")
    args = ap.parse_args()

    results = {}
    for f in args.files:
        if not f.exists():
            print(f"WARNING: {f} not found, skipping", file=sys.stderr)
            continue
        result = scan_file(f)
        if args.quiet_records:
            result = {k: v for k, v in result.items() if k != "records"}
        key = f"{f.parent.name}/{f.name}" if f.parent.name else f.name
        results[key] = result
        print(f"{f.name}: {result['valid_record_count']} valid records, "
              f"{result['rejected_or_truncated_signature_matches']} rejected signature matches")

    args.out.write_text(json.dumps(results, indent=2))
    print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()

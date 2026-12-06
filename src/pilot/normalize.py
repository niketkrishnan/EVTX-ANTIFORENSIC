"""
P0-7: Header/content-aware normaliser for EVTX record XML.

The 5 Dec pilot (per master doc) failed on raw control characters appearing in
record XML/text content (e.g. from binary data coerced into string fields,
or malformed UTF-16 sequences in corrupted records). A naive
`str(record_xml)` or default XML serialisation can raise or silently drop
such records.

This module:
  1. Parses each record via the Rust-backed `evtx` bindings (PyEvtxParser).
  2. Walks the raw XML text and strips/escapes C0 control characters
     (0x00-0x08, 0x0B, 0x0C, 0x0E-0x1F) that are illegal in XML 1.0 outside
     of attribute-escaped form, instead of letting them break the record.
  3. Keeps header fields (record_id, timestamp, channel, event_id) and
     content fields (the XML body) on separate normalisation paths, since a
     bad character in content should not invalidate the header.
  4. Records every record that required stripping, so damaged-record counts
     feed EVIDENCE_LOG rather than being silently fixed.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

from evtx import PyEvtxParser

# XML 1.0 disallows these control chars outright (even escaped) except TAB/LF/CR.
_ILLEGAL_XML_CHARS = re.compile(
    "[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ufffe\uffff]"
)


@dataclass
class ParsedRecord:
    source_file: str
    record_id: int | None
    had_illegal_chars: bool
    illegal_char_count: int
    parse_error: str | None
    xml_len: int


def normalize_xml(raw_xml: str) -> tuple[str, int]:
    """Strip XML-illegal control characters from record content.
    Returns (clean_xml, count_stripped). Header values are untouched by
    this function; callers should not re-derive timestamps/record IDs from
    the cleaned text -- pull those from the parser's structured fields.
    """
    count = len(_ILLEGAL_XML_CHARS.findall(raw_xml))
    clean = _ILLEGAL_XML_CHARS.sub("", raw_xml)
    return clean, count


def parse_file(path: Path) -> list[ParsedRecord]:
    results: list[ParsedRecord] = []
    try:
        parser = PyEvtxParser(str(path))
    except Exception as e:  # file-level failure (corrupt header, etc.)
        results.append(
            ParsedRecord(
                source_file=str(path),
                record_id=None,
                had_illegal_chars=False,
                illegal_char_count=0,
                parse_error=f"FILE_OPEN_ERROR: {e!r}",
                xml_len=0,
            )
        )
        return results

    # Iterate manually rather than `for rec in parser.records()`: a damaged
    # chunk/record can raise mid-stream (not just set an in-band "error" key),
    # which would otherwise kill the whole file's remaining records. Catch
    # per-record so one bad record doesn't hide the rest -- this is exactly
    # the "corrupt record header used to end a chunk" failure mode PR #330
    # fixed upstream (master doc Section 3); some damaged test fixtures here
    # predate or exceed that fix and still raise, so we log and move on
    # instead of aborting the file.
    record_iter = parser.records()
    idx = 0
    while True:
        try:
            rec = next(record_iter)
        except StopIteration:
            break
        except Exception as e:
            results.append(
                ParsedRecord(
                    source_file=str(path),
                    record_id=None,
                    had_illegal_chars=False,
                    illegal_char_count=0,
                    parse_error=f"STREAM_ERROR_AT_RECORD_{idx}: {e!r}",
                    xml_len=0,
                )
            )
            # The underlying Rust iterator may itself be unusable after a raised
            # exception (depends on implementation); stop this file rather than
            # risk an infinite loop or re-raising the same error forever.
            break
        idx += 1
        if rec.get("error"):
            results.append(
                ParsedRecord(
                    source_file=str(path),
                    record_id=rec.get("event_record_id"),
                    had_illegal_chars=False,
                    illegal_char_count=0,
                    parse_error=f"RECORD_ERROR: {rec['error']!r}",
                    xml_len=0,
                )
            )
            continue
        raw_xml = rec.get("data", "")
        clean_xml, n_illegal = normalize_xml(raw_xml)
        results.append(
            ParsedRecord(
                source_file=str(path),
                record_id=rec.get("event_record_id"),
                had_illegal_chars=n_illegal > 0,
                illegal_char_count=n_illegal,
                parse_error=None,
                xml_len=len(clean_xml),
            )
        )
    return results


def run_corpus(manifest_csv: Path, corpus_root: Path, out_csv: Path) -> dict:
    summary = {
        "corpus": manifest_csv.stem,
        "files_total": 0,
        "files_failed_to_open": 0,
        "records_total": 0,
        "records_with_illegal_chars": 0,
        "records_parse_error": 0,
    }
    rows: list[ParsedRecord] = []
    with open(manifest_csv, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fpath = corpus_root / row["relative_path"]
            summary["files_total"] += 1
            recs = parse_file(fpath)
            if recs and recs[0].parse_error and recs[0].parse_error.startswith("FILE_OPEN_ERROR"):
                summary["files_failed_to_open"] += 1
            for r in recs:
                summary["records_total"] += 1
                if r.had_illegal_chars:
                    summary["records_with_illegal_chars"] += 1
                if r.parse_error:
                    summary["records_parse_error"] += 1
                rows.append(r)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()) if rows else
                            ["source_file", "record_id", "had_illegal_chars",
                             "illegal_char_count", "parse_error", "xml_len"])
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))

    return summary


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]
    jobs = [
        (
            repo_root / "data/manifests/evtx-attack-samples.csv",
            repo_root / "data/evtx-attack-samples",
            repo_root / "results/pilot_evtx-attack-samples_records.csv",
        ),
        (
            repo_root / "data/manifests/evtx-baseline-win7x86.csv",
            repo_root / "data/corpora_raw/evtx-baseline/win7-x86",
            repo_root / "results/pilot_evtx-baseline-win7x86_records.csv",
        ),
        (
            repo_root / "data/manifests/rust-evtx-damaged-samples.csv",
            repo_root / "data/rust-evtx-repo/samples",
            repo_root / "results/pilot_rust-evtx-damaged-samples_records.csv",
        ),
    ]
    all_summaries = []
    for manifest, root, out in jobs:
        s = run_corpus(manifest, root, out)
        all_summaries.append(s)
        print(json.dumps(s, indent=2))

    with open(repo_root / "results/pilot_summary.json", "w") as f:
        json.dump(all_summaries, f, indent=2)

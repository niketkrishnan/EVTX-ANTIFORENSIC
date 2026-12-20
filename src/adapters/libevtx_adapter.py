"""
src/adapters/libevtx_adapter.py — A-2 adapter for libevtx (evtxinfo /
evtxexport).

docs/SCHEMA.md "ID spaces": evtxexport's "Event number" field is a
sequential EXPORT INDEX (1, 2, 3... in output order), not the record's real
EventRecordId — confirmed by cross-checking against evtx_dump/EvtxECmd on a
known record (same finding already in checker.py's
ids_from_libevtx_export() docstring, independently re-confirmed here
against the real committed sample files before writing this adapter). There
is no per-record ID this tool's CLI output can supply, so this adapter
CANNOT do per-record recovery_status classification and does not pretend
to — build_canonical_records() always returns an empty list of per-record
CanonicalRecords, plus a separate aggregate summary (see
parse_evtxinfo_counts()) that mirrors what run_log.csv already captures.

If libevtx ever needs real per-record cross-referencing, that requires its
library API (not the `evtxexport`/`evtxinfo` CLI tools), which is out of
scope for this adapter.
"""
from __future__ import annotations

import re
from pathlib import Path

_COUNT_RE = re.compile(r"Number of records\s*:\s*(\d+)")
_RECOVERED_COUNT_RE = re.compile(r"Number of recovered records\s*:\s*(\d+)")


def parse_evtxinfo_counts(evtxinfo_path: Path) -> dict | None:
    """Aggregate counts only — see module docstring for why no per-record
    IDs are available from this tool."""
    if not evtxinfo_path.exists():
        return None
    text = evtxinfo_path.read_text(errors="replace")
    n = _COUNT_RE.search(text)
    nr = _RECOVERED_COUNT_RE.search(text)
    if n is None:
        return None
    return dict(
        record_count=int(n.group(1)),
        recovered_record_count=int(nr.group(1)) if nr else None,
    )


def build_canonical_records(
    output_path: Path, ledger_path: Path, scenario_id: str, run_id: str, file_variant: str
) -> list[dict]:
    """Always [] — see module docstring. Kept with this signature so the
    runner (src/runner/run_adapters.py) can call every tool's adapter
    uniformly; callers that need libevtx's numbers should call
    parse_evtxinfo_counts() on the matching *_evtxinfo.txt file directly."""
    return []

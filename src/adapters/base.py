"""
src/adapters/base.py — shared helpers for the A-2 per-tool adapters.

Each adapter in this package turns one recovery tool's native output into a
list of CanonicalRecord dicts matching data/schema/record.schema.json. See
docs/SCHEMA.md before changing anything here, especially the "ID spaces"
section — it is easy to silently compare two tools' incomparable ID fields.

This module intentionally duplicates a little logic already in
scripts/checker.py (JSON-or-JSONL loading, the ledger clear-boundary
calculation) rather than importing from it, so the adapters package has no
dependency on the C5 checker and can be reviewed/adopted independently of it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"

RECOVERY_LIVE = "live"
RECOVERY_SLACK = "recovered-from-slack"
RECOVERY_UNALLOCATED = "recovered-from-unallocated"  # not yet assigned by any adapter — see docs/SCHEMA.md
RECOVERY_VSS = "recovered-from-vss"                  # not yet assigned by any adapter — see docs/SCHEMA.md
RECOVERY_RETAINED = "retained-not-cleared"
RECOVERY_MISSED = "missed"


def load_json_flex(path: Path) -> list[dict]:
    """Load a tool output file that may be a single JSON object, a JSON
    array, or newline-delimited JSON (tools in this project have produced
    all three — see e.g. the single-object EvtxECmd sample in
    data/recovery-results/evtxecmd/wevtutil-cl-run-001_after/)."""
    with open(path, encoding="utf-8-sig") as f:
        content = f.read().strip()
    if not content:
        return []
    try:
        data = json.loads(content)
        if isinstance(data, dict):
            data = [data]
        return data
    except json.JSONDecodeError:
        return [json.loads(line) for line in content.splitlines() if line.strip()]


def load_ledger(ledger_path: Path) -> dict:
    with open(ledger_path, encoding="utf-8-sig") as f:
        return json.load(f)


def ledger_clear_boundary(ledger: dict, is_control_run: bool = False) -> int | None:
    """Highest pre_tampering header_record_id in the ledger, or None if
    either (a) the ledger has no pre-tampering events, or (b) the caller
    explicitly says this is a Tier 1 clean/control run (is_control_run=True)
    — a control run has old low-numbered records too, but nothing cleared
    them, so they must NOT be classified as 'recovered-from-slack' just for
    having a low ID.

    is_control_run must be passed explicitly by the caller (who knows which
    scenario this is), NOT inferred from the ledger's own `technique` field.
    That field is documented in docs/LEDGER_SCHEMA.md as "NOT yet
    implemented... linking a ledger to the technique that consumed it", and
    this is not theoretical: the real, committed M0 ledger for
    wevtutil-cl-run-001 — an actual completed clear — has `"technique":
    null`, discovered while testing this module against the real repo data
    (not a fixture). Trusting that field would have silently mis-classified
    every M0 run as a control run. checker.py's own ledger_clear_boundary()
    sidesteps this by simply never being called on control ledgers in the
    first place; this module is called on both, so it needs the explicit
    flag."""
    if is_control_run:
        return None
    ids = [e["header_record_id"] for e in ledger.get("pre_tampering_events", [])]
    return max(ids) if ids else None


def ledger_pretampering_ids(ledger: dict) -> set[int]:
    return {e["header_record_id"] for e in ledger.get("pre_tampering_events", [])}


def classify(event_record_id: int | None, file_variant: str, boundary: int | None) -> str:
    """The status rule from docs/SCHEMA.md 'Status classification rule',
    steps 2-4. Step 5 (emitting 'missed' records for ledgered events absent
    from a tool's own ID set) is handled by build_missed_records() below,
    not here, since it needs the full ledger id set rather than one record
    at a time."""
    if event_record_id is None:
        return RECOVERY_LIVE  # should not normally be reached; callers should filter Nones first
    if file_variant == "before" or boundary is None:
        return RECOVERY_LIVE
    if event_record_id <= boundary:
        return RECOVERY_SLACK
    return RECOVERY_LIVE


def canonical_record(
    *,
    source_tool: str,
    source_file: str,
    scenario_id: str,
    run_id: str,
    file_variant: str,
    event_record_id: int | None,
    boundary: int | None,
    chunk_number: int | None = None,
    timestamp_utc: str | None = None,
    event_id: int | None = None,
    provider: str | None = None,
    channel: str | None = None,
    computer: str | None = None,
    user_sid: str | None = None,
    raw_excerpt: str | None = None,
    recovery_status_override: str | None = None,
) -> dict[str, Any]:
    status = recovery_status_override or classify(event_record_id, file_variant, boundary)
    return {
        "schema_version": SCHEMA_VERSION,
        "source_tool": source_tool,
        "source_file": source_file,
        "scenario_id": scenario_id,
        "run_id": run_id,
        "file_variant": file_variant,
        "header": {
            "event_record_id": event_record_id,
            "chunk_number": chunk_number,
            "timestamp_utc": timestamp_utc,
        },
        "content": {
            "event_id": event_id,
            "provider": provider,
            "channel": channel,
            "computer": computer,
            "user_sid": user_sid,
            "raw_excerpt": raw_excerpt,
        },
        "recovery_status": status,
        "ledger_clear_boundary": boundary,
    }


def technique_is_destructive(before_ids: set[int], after_ids: set[int]) -> bool | None:
    """Did this technique actually remove anything from the log, or did it
    just suppress future logging while leaving every existing record alone?

    Found empirically, not theoretically: an M0 Invoke-Phant0m run reported
    a 'recovered-from-slack' rate of 1.0 across all three tools, which
    turned out to mean the before-file's 1796 records (IDs 1-1796) were
    ALL still present untouched in the after-file (IDs 1-1797, i.e. exactly
    one new record appended) — nothing was ever cleared, so there was
    nothing to "recover." Phant0m's documented mechanism (kill the
    EventLog service's logging thread to suppress future events) is
    consistent with this: it is not a truncating technique the way
    wevtutil_cl / mimikatz_clear / clear-eventlog are.

    Returns False when before_ids is a non-empty subset of after_ids (every
    pre-existing record is still there -> non-destructive). Returns None
    (not True) when there is nothing to compare — an empty before_ids means
    the caller never gave us a before-file, and the question cannot be
    answered, which must NOT be silently treated as "yes, destructive"."""
    if not before_ids:
        return None
    return not before_ids.issubset(after_ids)


def relabel_if_non_destructive(
    records: list[dict], before_ids: set[int] | None, after_ids: set[int]
) -> list[dict]:
    """Post-process one tool's after-file records in place: if the
    technique turns out not to have been destructive (see
    technique_is_destructive), every 'recovered-from-slack' verdict is
    relabeled 'retained-not-cleared' — same records, same IDs, corrected
    label. Call this AFTER build_missed_records (missed records are
    unaffected either way: if nothing was destroyed, there should be zero
    of them, which is itself a useful cross-check — see
    docs/A4_VALIDATION_REPORT.md).

    No-op (returns records unchanged) when before_ids is None/empty — i.e.
    without a before-file to check against, adapters keep their original
    'recovered-from-slack' label rather than guessing. This means a
    recoverable_fraction computed with no before-file available may
    overstate recoverability for a non-destructive technique; callers
    should supply before_ids whenever they can (the runner does, see
    src/runner/run_adapters.py)."""
    if technique_is_destructive(before_ids or set(), after_ids) is False:
        for r in records:
            if r["recovery_status"] == RECOVERY_SLACK:
                r["recovery_status"] = RECOVERY_RETAINED
    return records


def ledger_integrity_warnings(ledger: dict) -> list[str]:
    """Data-quality checks on the ledger itself, surfaced rather than
    silently absorbed. Found empirically: the real M0 wevtutil-cl-run-001
    ledger has two DISTINCT marker_ids (...-0001-logon and ...-0002-logon)
    both resolving to the exact same header_record_id (1698), same
    timestamp, same message text -- the ledger generator asked for two
    separate logon markers but Get-WinEvent returned the same pre-existing
    event for both (most likely: the two markers were generated too close
    together in time for a second, distinct logon event to occur between
    them). The de-duplicated ID set (ledger_pretampering_ids) already
    handles this correctly for classification purposes (13 unique IDs, not
    14) -- this function exists so the discrepancy is visible in run logs
    and reports instead of disappearing into a set()."""
    warnings = []
    seen: dict[int, list[str]] = {}
    for e in ledger.get("pre_tampering_events", []):
        seen.setdefault(e["header_record_id"], []).append(e["marker_id"])
    for rid, marker_ids in seen.items():
        if len(marker_ids) > 1:
            warnings.append(
                f"header_record_id {rid} is claimed by {len(marker_ids)} distinct marker_ids "
                f"{marker_ids} -- likely two markers resolved to the same pre-existing Windows "
                f"event rather than two distinct events; de-duplicated to 1 for classification."
            )
    return warnings


def build_missed_records(
    *,
    source_tool: str,
    source_file: str,
    scenario_id: str,
    run_id: str,
    ledger: dict,
    reported_ids: set[int],
    is_control_run: bool = False,
) -> list[dict]:
    """Step 5 of the status rule: one 'missed' record per ledgered
    pre-tampering event this tool's after-file output does not contain.
    Only meaningful for file_variant == 'after' — a before-file 'missing' a
    ledgered event would mean the tool can't even read ground truth, which
    is a different, more basic failure (flag it, don't silently skip it).
    Also skipped for control runs: 'missed' here specifically means
    anti-forensic non-recovery, which has no meaning when nothing was
    cleared (see ledger_clear_boundary's is_control_run docstring)."""
    boundary = ledger_clear_boundary(ledger, is_control_run=is_control_run)
    if boundary is None:
        return []  # no clear technique on this run — nothing to have survived or been missed
    out = []
    for rid in sorted(ledger_pretampering_ids(ledger) - reported_ids):
        out.append(
            canonical_record(
                source_tool=source_tool,
                source_file=source_file,
                scenario_id=scenario_id,
                run_id=run_id,
                file_variant="after",
                event_record_id=rid,
                boundary=boundary,
                recovery_status_override=RECOVERY_MISSED,
            )
        )
    return out

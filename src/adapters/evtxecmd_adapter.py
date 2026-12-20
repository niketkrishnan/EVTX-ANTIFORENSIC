"""
src/adapters/evtxecmd_adapter.py — A-2 adapter for EvtxECmd's JSON output.

Uses EventRecordId only, never RecordNumber. docs/SCHEMA.md "ID spaces"
explains why: RecordNumber is the raw on-disk chunk-local header field and
resets after a clear (confirmed: a cleared log's first record has
RecordNumber=1 but EventRecordId=1759, matching evtx_dump/Velociraptor's
1759 exactly) — the two fields are not comparable, and this project was
burned by that once already (see checker.py's ids_from_evtxecmd() docstring,
same finding, independently re-confirmed here against the real committed
sample files before writing this adapter).

EvtxECmd is Windows-only and was run on the lab VM, not by this adapter or
by src/runner/ (see docs/SCHEMA.md "Known gaps") — this module only parses
its already-produced output.
"""
from __future__ import annotations

from pathlib import Path

from .base import (
    build_missed_records,
    canonical_record,
    ledger_clear_boundary,
    load_json_flex,
    load_ledger,
    relabel_if_non_destructive,
)


def parse(output_path: Path) -> list[dict]:
    if not output_path.exists():
        return []
    records = []
    for r in load_json_flex(output_path):
        v = r.get("EventRecordId")
        if v is None:
            continue
        records.append(
            dict(
                event_record_id=int(v),
                timestamp_utc=r.get("TimeCreated"),
                event_id=r.get("EventId"),
                provider=r.get("Provider"),
                channel=r.get("Channel"),
                computer=r.get("Computer"),
                user_sid=_extract_user_sid(r),
            )
        )
    return records


def _extract_user_sid(r: dict) -> str | None:
    """EvtxECmd's UserName field is already "DOMAIN\\user" when present —
    use it as-is rather than re-parsing PayloadData1's "SID: (...)" text,
    which is free-form per MapDescription and not reliably structured."""
    return r.get("UserName")


def build_canonical_records(
    output_path: Path, ledger_path: Path, scenario_id: str, run_id: str, file_variant: str,
    is_control_run: bool = False,
    before_output_path: Path | None = None,
) -> list[dict]:
    ledger = load_ledger(ledger_path)
    boundary = ledger_clear_boundary(ledger, is_control_run=is_control_run)
    parsed = parse(output_path)

    out = [
        canonical_record(
            source_tool="evtxecmd",
            source_file=str(output_path),
            scenario_id=scenario_id,
            run_id=run_id,
            file_variant=file_variant,
            event_record_id=r["event_record_id"],
            boundary=boundary,
            timestamp_utc=r["timestamp_utc"],
            event_id=r["event_id"],
            provider=r["provider"],
            channel=r["channel"],
            computer=r["computer"],
            user_sid=r["user_sid"],
        )
        for r in parsed
    ]

    if file_variant == "after":
        reported_ids = {r["event_record_id"] for r in parsed}
        out += build_missed_records(
            source_tool="evtxecmd",
            source_file=str(output_path),
            scenario_id=scenario_id,
            run_id=run_id,
            ledger=ledger,
            reported_ids=reported_ids,
            is_control_run=is_control_run,
        )

        # Relabel 'recovered-from-slack' -> 'retained-not-cleared' when the
        # technique turns out not to have truncated the file at all (see
        # base.technique_is_destructive -- found on an M0 Invoke-Phant0m run).
        # No-op if before_output_path wasn't supplied.
        before_ids = None
        if before_output_path is not None:
            before_ids = {r["event_record_id"] for r in parse(before_output_path)}
        relabel_if_non_destructive(out, before_ids, reported_ids)
    return out

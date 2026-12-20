"""
src/adapters/evtx_dump_adapter.py — A-2 adapter for Rust evtx's `evtx_dump
--recover-records` XML output.

Parsing logic mirrors scripts/checker.py's ids_from_evtx_dump() /
timestamps_from_evtx_dump() exactly (same regexes, same fields) — this is a
deliberate, reviewed re-implementation, not a reinterpretation, so switching
between the two tools should never produce different ID sets for the same
file. See docs/SCHEMA.md "ID spaces": evtx_dump's EventRecordID is in the
same semantic ID space as Velociraptor's and EvtxECmd's EventRecordId.
"""
from __future__ import annotations

import re
from pathlib import Path

from .base import (
    build_missed_records,
    canonical_record,
    ledger_clear_boundary,
    load_ledger,
    relabel_if_non_destructive,
)

_RECORD_ID_RE = re.compile(r"EventRecordID>(\d+)")
_TIMESTAMP_RE = re.compile(r'TimeCreated SystemTime="([^"]+)"')
_EVENT_ID_RE = re.compile(r"<EventID[^>]*>(\d+)</EventID>")
_PROVIDER_RE = re.compile(r'Provider Name="([^"]+)"')
_CHANNEL_RE = re.compile(r"<Channel>([^<]*)</Channel>")
_COMPUTER_RE = re.compile(r"<Computer>([^<]*)</Computer>")

# evtx_dump's XML output is a sequence of "Record N\n<Event ...>...</Event>"
# blocks; split on the "Record " marker it prints before each one.
_RECORD_SPLIT_RE = re.compile(r"^Record \d+$", re.MULTILINE)


def parse(output_path: Path) -> list[dict]:
    """Return one dict per <Event> block, with whatever fields this
    particular record's XML happens to contain (sparse by nature — e.g. not
    every event has a Provider Name)."""
    if not output_path.exists():
        return []
    text = output_path.read_text(errors="replace")
    blocks = _RECORD_SPLIT_RE.split(text)
    records = []
    for block in blocks:
        m = _RECORD_ID_RE.search(block)
        if not m:
            continue  # not an event block (e.g. leading preamble before the first "Record 1")
        ts = _TIMESTAMP_RE.search(block)
        eid = _EVENT_ID_RE.search(block)
        prov = _PROVIDER_RE.search(block)
        chan = _CHANNEL_RE.search(block)
        comp = _COMPUTER_RE.search(block)
        records.append(
            dict(
                event_record_id=int(m.group(1)),
                timestamp_utc=ts.group(1) if ts else None,
                event_id=int(eid.group(1)) if eid else None,
                provider=prov.group(1) if prov else None,
                channel=chan.group(1) if chan else None,
                computer=comp.group(1) if comp else None,
            )
        )
    return records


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
            source_tool="evtx_dump",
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
        )
        for r in parsed
    ]

    if file_variant == "after":
        reported_ids = {r["event_record_id"] for r in parsed}
        out += build_missed_records(
            source_tool="evtx_dump",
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

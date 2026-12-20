"""
src/adapters/velociraptor_adapter.py — A-2 adapter for Velociraptor's
carve_evtx VQL query output (one JSON object per line: {"id": ..., "recovered": ...}).

Checked against every *.jsonl file actually committed under
data/recovery-results/velociraptor/: the schema really is this sparse in
practice (id + recovered only) — no timestamp, event ID, provider, etc. are
available from this tool's output, so `content` is always empty here. That
is a real limitation of carve_evtx's current output, not an adapter bug.
"""
from __future__ import annotations

import json
from pathlib import Path

from .base import (
    build_missed_records,
    canonical_record,
    ledger_clear_boundary,
    load_ledger,
    relabel_if_non_destructive,
)


def parse(output_path: Path) -> list[dict]:
    if not output_path.exists():
        return []
    records = []
    for line in output_path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("id") is not None:
            records.append(dict(event_record_id=int(row["id"]), recovered=row.get("recovered")))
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
            source_tool="velociraptor",
            source_file=str(output_path),
            scenario_id=scenario_id,
            run_id=run_id,
            file_variant=file_variant,
            event_record_id=r["event_record_id"],
            boundary=boundary,
        )
        for r in parsed
    ]

    if file_variant == "after":
        reported_ids = {r["event_record_id"] for r in parsed}
        out += build_missed_records(
            source_tool="velociraptor",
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

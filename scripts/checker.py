#!/usr/bin/env python3
"""
checker.py — C5 cross-tool consistency / abstention checker.

Design (per docs/DESIGN.md Section 5.8):
  - Never resolve disagreement by majority vote. With 4 tools, the realistic
    disagreement pattern is 1-sees-it-3-don't, not 2-vs-2 — majority voting
    would silently side with the blind tools and erase the signal.
  - Flag records that predate a logged clear event (ledger cross-reference).

For each (technique, run_id, variant) file, this builds the union of every
record ID any tool reports, and classifies each ID:
  - confirmed              : 2+ independently-implemented tools report it
  - single-source-unconfirmed : exactly 1 tool reports it (never discarded —
                                this is the project's core finding, e.g.
                                libevtx alone seeing 93 mimikatz candidates)
  - absent-but-byte-present : 0 tools report it, but the independent
                                byte-level reference counter (reference_counts.json)
                                found a valid record signature at that ID anyway —
                                the strongest "every tool missed this" signal
  - pre-clear-residual (tag, not a verdict): the record ID predates the
    ledger's logged clear-event record ID for this run — applied on top of
    whichever verdict above it got, not instead of it.

Each tool's record-ID set, and why:
  - evtx_dump      : --recover-records output (best-effort mode)
  - libevtx        : union of evtxexport -m items (active) and
                      evtxexport -m recovered (slack content it could actually
                      reconstruct — most files: empty, per the project's
                      detected-but-unrecoverable finding)
  - velociraptor   : carve_evtx jsonl, all rows (active + any carved)
  - EvtxECmd       : RecordNumber field, default mode (no recovery mode used
                      in this tool, matching how it was actually run)

Usage:
    python3 checker.py --recovery-results /path/to/recovery-results \
                        --reference-counts /path/to/reference_counts.json \
                        --results-root /path/to/data/results \
                        --out checker_verdicts.csv
"""
import argparse
import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

FILETIME_EPOCH = datetime(1601, 1, 1)

# Plausibility window for the absent-but-byte-present check: a raw byte-level
# signature match whose decoded FILETIME falls way outside any date this
# project could plausibly have produced is virtually certain to be a
# coincidental 0x2a2a0000 match inside slack/BinXML payload noise, not a real
# record evtx_dump/velociraptor missed. Caught by hand earlier in this
# project's M-series analysis (a "survivor" decoding to year 1605) -- this
# generalizes that same manual check into the checker itself so it isn't
# re-discovered by hand on every new dataset. Window is deliberately generous
# (the project's own operation spans Dec 2026; this allows for VM clock drift
# or an older snapshot's baseline activity) rather than tight.
PLAUSIBLE_YEAR_MIN = 2015
PLAUSIBLE_YEAR_MAX = 2030


def filetime_ticks_to_year(ticks):
    try:
        return (FILETIME_EPOCH + timedelta(microseconds=ticks / 10)).year
    except (OverflowError, OSError, ValueError):
        return None


def iso_to_filetime_ticks(s):
    """Exact 100ns-tick FILETIME value from an ISO8601 string, matching the
    precision of the byte-level reference counter's raw time_created_filetime
    field exactly -- avoids float rounding (datetime/timedelta microsecond
    math silently drops the FILETIME's 7th digit and causes near-miss
    false negatives on an exact-match join)."""
    s = s.rstrip("Z")
    head, _, frac = s.partition(".")
    dt = datetime.strptime(head, "%Y-%m-%dT%H:%M:%S")
    frac = (frac + "0000000")[:7]  # pad/truncate to exactly 7 digits (100ns)
    delta = dt - FILETIME_EPOCH
    return delta.days * 864000000000 + delta.seconds * 10000000 + int(frac)


def load_json_flex(path):
    with open(path, encoding="utf-8-sig") as f:
        content = f.read().strip()
    try:
        data = json.loads(content)
        if isinstance(data, dict):
            data = [data]
        return data
    except json.JSONDecodeError:
        return [json.loads(l) for l in content.splitlines() if l.strip()]


def ids_from_evtx_dump(path):
    if not path.exists():
        return set()
    txt = path.read_text(errors="replace")
    return set(int(x) for x in re.findall(r"EventRecordID>(\d+)", txt))


def timestamps_from_evtx_dump(path):
    """datetimes (microsecond precision) of every record evtx_dump reports —
    used as the semantic-tool reference set for timestamp-matching against
    the byte-level scanner's raw-header record_numbers (different numbering
    scheme, see ids_from_evtxecmd's docstring)."""
    if not path.exists():
        return set()
    txt = path.read_text(errors="replace")
    out = set()
    for m in re.findall(r'TimeCreated SystemTime="([^"]+)"', txt):
        try:
            out.add(iso_to_filetime_ticks(m))
        except ValueError:
            continue
    return out


def ids_from_libevtx_export(path):
    """NOTE: evtxexport's "Event number" field is a sequential EXPORT INDEX
    (1, 2, 3... in output order), NOT the record's actual EventRecordID —
    confirmed by cross-checking against evtx_dump/EvtxECmd on a known record.
    libevtx's CLI output therefore cannot be used for per-record-ID
    cross-referencing; it contributes only via evtxinfo's aggregate counts
    in run_log.csv, which the summary already captures. Returns empty set
    deliberately so it is never silently mismatched against real IDs."""
    return set()


def ids_from_velociraptor(path):
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
            if row.get("id") is not None:
                ids.add(int(row["id"]))
        except json.JSONDecodeError:
            continue
    return ids


def ids_from_evtxecmd(path):
    """Use EventRecordId (the semantic/XML value), not RecordNumber (the raw
    on-disk header field) — EvtxECmd is the only tool that exposes both, and
    RecordNumber is NOT comparable to what evtx_dump/Velociraptor report
    (confirmed: on a cleared log's first record, RecordNumber=1 while
    EventRecordId=1759, matching evtx_dump/Velociraptor's 1759 exactly)."""
    if not path.exists():
        return set()
    data = load_json_flex(path)
    ids = set()
    for r in data:
        v = r.get("EventRecordId")
        if v is not None:
            ids.add(int(v))
    return ids


def ledger_clear_boundary(ledger_path):
    """Return the highest pre_tampering header_record_id in the ledger —
    anything at or below this ID predates the logged clear event."""
    if not ledger_path.exists():
        return None
    with open(ledger_path, encoding="utf-8-sig") as f:
        data = json.load(f)
    ids = [e["header_record_id"] for e in data.get("pre_tampering_events", [])]
    return max(ids) if ids else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recovery-results", type=Path, required=True)
    ap.add_argument("--reference-counts", type=Path, required=True)
    ap.add_argument("--results-root", type=Path, required=True,
                     help="data/results/ — holds the ledgers")
    ap.add_argument("--out", type=Path, default=Path("checker_verdicts.csv"))
    args = ap.parse_args()

    RR = args.recovery_results
    with open(args.reference_counts) as f:
        ref = json.load(f)

    # Auto-discovered from --results-root instead of hardcoded, so this same
    # checker works against any M-value's results folder (data/results/ for
    # the original T-4 M0 data, data/results-M1/, data/results-M2/, etc. for
    # the M-series), not just the original 4 T-4 folders. Each tech_full
    # subfolder is expected to contain exactly one ledger_<tech_short>_<run_id>.json
    # (same naming convention the rest of this script already assumes).
    TECHNIQUES = {}
    for sub in sorted(args.results_root.iterdir()):
        if not sub.is_dir():
            continue
        ledgers = list(sub.glob("ledger_*.json"))
        if not ledgers:
            continue
        tech_full = sub.name
        # pull run_id out of the ledger filename itself rather than assuming
        # it matches tech_full's own "-run-NNN" suffix, since that's already
        # derived from tech_full a few lines below in the main loop anyway
        TECHNIQUES[tech_full] = None  # value unused; kept as a dict for a minimal diff

    rows = []
    summary = []

    for tech_full in TECHNIQUES:
        tech_short, run_id = tech_full.rsplit("-run-", 1)
        run_id = "run-" + run_id
        ledger_path = args.results_root / tech_full / f"ledger_{tech_short}_{run_id}.json"
        clear_boundary = ledger_clear_boundary(ledger_path)

        for variant in ["before", "after"]:
            tool_ids = {}
            tool_ids["evtx_dump"] = ids_from_evtx_dump(
                RR / "evtx_dump" / f"{tech_full}_{variant}_recover.xml")
            tool_ids["libevtx"] = (
                ids_from_libevtx_export(RR / "libevtx" / f"{tech_full}_{variant}_evtxexport_items.txt")
                | ids_from_libevtx_export(RR / "libevtx" / f"{tech_full}_{variant}_evtxexport_recovered.txt")
            )
            tool_ids["velociraptor"] = ids_from_velociraptor(
                RR / "velociraptor" / f"{tech_full}_{variant}.jsonl")
            evtxecmd_dir = RR / "evtxecmd" / f"{tech_full}_{variant}"
            json_files = list(evtxecmd_dir.glob("*Output.json")) if evtxecmd_dir.exists() else []
            tool_ids["EvtxECmd"] = ids_from_evtxecmd(json_files[0]) if json_files else set()

            all_ids = set().union(*tool_ids.values())

            # Byte-level ground truth: raw header record_number + its own
            # timestamp. record_number is NOT comparable to the semantic IDs
            # above (confirmed: a cleared log's first record has raw
            # record_number=1 but semantic EventRecordId=1759 — see
            # ids_from_evtxecmd docstring), so matching happens on timestamp
            # instead, which both sides carry at matching precision.
            ref_key = None
            for k in ref:
                if k.startswith(tech_full) and variant in k.split("/")[-1].lower():
                    ref_key = k
                    break
            byte_records = ref[ref_key].get("records", []) if ref_key else []

            semantic_timestamps = timestamps_from_evtx_dump(
                RR / "evtx_dump" / f"{tech_full}_{variant}_recover.xml")

            counts = {t: len(ids) for t, ids in tool_ids.items()}
            n_confirmed = n_single = n_absent_byte = n_preclear = 0

            for rid in sorted(all_ids):
                supporting = [t for t, ids in tool_ids.items() if rid in ids]
                verdict = "confirmed" if len(supporting) >= 2 else "single-source-unconfirmed"
                if verdict == "confirmed":
                    n_confirmed += 1
                else:
                    n_single += 1

                pre_clear = clear_boundary is not None and rid <= clear_boundary
                if pre_clear:
                    n_preclear += 1

                rows.append(dict(
                    technique=tech_short, run_id=run_id, file_variant=variant,
                    record_id=rid, verdict=verdict,
                    supporting_tools=";".join(supporting) if supporting else "",
                    supporting_tool_count=len(supporting),
                    pre_clear_residual=pre_clear,
                ))

            # byte-level records whose timestamp no semantic tool's output
            # contains at all -- the strongest "every tool missed this" signal
            n_implausible_filtered = 0
            for brec in byte_records:
                ts = brec["time_created_filetime"]  # already exact 100ns ticks
                if ts in semantic_timestamps:
                    continue
                year = filetime_ticks_to_year(ts)
                if year is None or not (PLAUSIBLE_YEAR_MIN <= year <= PLAUSIBLE_YEAR_MAX):
                    # Coincidental signature match in slack/BinXML noise, not a
                    # genuine record any tool could have been expected to find.
                    n_implausible_filtered += 1
                    continue
                n_absent_byte += 1
                rows.append(dict(
                    technique=tech_short, run_id=run_id, file_variant=variant,
                    record_id=f"byte-offset-{brec['offset']}", verdict="absent-but-byte-present",
                    supporting_tools="", supporting_tool_count=0,
                    pre_clear_residual="",  # raw header record_number not meaningfully comparable to boundary
                ))

            summary.append(dict(
                technique=tech_short, run_id=run_id, file_variant=variant,
                evtx_dump=counts["evtx_dump"], libevtx=counts["libevtx"],
                velociraptor=counts["velociraptor"], evtxecmd=counts["EvtxECmd"],
                confirmed=n_confirmed, single_source_unconfirmed=n_single,
                absent_but_byte_present=n_absent_byte,
                implausible_filtered=n_implausible_filtered,
                pre_clear_residual_total=n_preclear,
                ledger_clear_boundary=clear_boundary,
            ))

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["technique","run_id","file_variant","record_id","verdict",
                                           "supporting_tools","supporting_tool_count","pre_clear_residual"])
        w.writeheader()
        for r in rows:
            w.writerow(r)

    summary_path = args.out.with_name(args.out.stem + "_summary.csv")
    with open(summary_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        for r in summary:
            w.writerow(r)

    print(f"{len(rows)} per-record verdicts -> {args.out}")
    print(f"Per-file summary -> {summary_path}\n")
    for s in summary:
        print(f"{s['technique']:<16}{s['file_variant']:<8} "
              f"confirmed={s['confirmed']:<6} single-source={s['single_source_unconfirmed']:<6} "
              f"absent-but-byte-present={s['absent_but_byte_present']:<6} "
              f"implausible-filtered={s['implausible_filtered']:<6} "
              f"pre-clear-residual={s['pre_clear_residual_total']}")


if __name__ == "__main__":
    main()

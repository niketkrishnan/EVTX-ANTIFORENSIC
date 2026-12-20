#!/usr/bin/env python3
"""
src/runner/run_adapters.py — A-3 runner harness (master doc Section 5.4 /
Phase R, A-3 in docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md).

"One command runs a tool set over a manifest and writes results with run ID
and environment record." This replaces scripts/run_sweep.py's ad hoc,
hardcoded-path, no-run-ID approach (kept as-is for the T-4 historical record
— not modified by this change) with something manifest-driven and reusable
across M0/M1/M2/M3 and any future M-value, with a few concrete improvements
A-3 actually asks for and run_sweep.py does not have:

  - a run_id (uuid4) per invocation of this script, and a per-entry run_id
    so individual results are traceable even if the manifest is re-run
  - an environment record (python/platform/host, git commit if available)
    written once per invocation, not re-derived by hand each time
  - resource limits (CPU time, address space) on every subprocess it
    actually spawns, not just a wall-clock timeout
  - a uniform status per manifest entry: ok | timeout | crash | missing_tool
    | missing_input | invoked_externally (see docs/SCHEMA.md "Known gaps"
    for why EvtxECmd is always invoked_externally — it is Windows-only and
    runs on the lab VM, never here)
  - canonical records via src/adapters/, not just raw tool stdout

Manifest format: JSON list of objects, see manifest.example.json in this
directory. Each entry describes ONE (tool, technique, run_id, variant) pair.

Usage:
    python3 src/runner/run_adapters.py \
        --manifest src/runner/manifest.example.json \
        --results-root data/results-M1 \
        --out data/runner-results/

This only invokes tools that are actually callable from this Linux
environment (evtx_dump, libevtx, Velociraptor) — see
docs/SCHEMA.md "Known gaps" for EvtxECmd.
"""
from __future__ import annotations

import argparse
import json
import platform
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from src.adapters import ADAPTERS  # noqa: E402
from src.adapters.base import ledger_integrity_warnings, load_ledger  # noqa: E402

DEFAULT_TIMEOUT_SECONDS = 120
DEFAULT_CPU_SECONDS = 120
DEFAULT_MEMORY_BYTES = 2 * 1024 * 1024 * 1024  # 2 GiB


def _resource_limiter(cpu_seconds: int, memory_bytes: int):
    """preexec_fn for subprocess.run — POSIX only (the project's Linux-side
    tooling; EvtxECmd runs on the Windows VM and is never spawned here, see
    module docstring)."""

    def _limit():
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
        resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))

    return _limit


def environment_record() -> dict:
    commit = None
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, timeout=5
        ).stdout.strip() or None
    except Exception:
        pass
    return dict(
        python_version=platform.python_version(),
        platform=platform.platform(),
        hostname=platform.node(),
        repo_commit=commit,
    )


def run_one(
    entry: dict, results_root: Path, out_dir: Path, run_uuid: str, before_output_path: Path | None = None
) -> dict:
    """Execute (if entry has a command) or ingest (if it does not) one
    manifest entry, then call its adapter. Always returns a status, never
    raises — one bad entry must not take down the whole sweep (A-3's own
    "logging of status/crash/hang" requirement implies the harness survives
    exactly the failures it is meant to log)."""
    tool = entry["tool"]
    scenario_id = entry["scenario_id"]
    run_id = entry["run_id"]
    variant = entry["file_variant"]
    output_path = Path(entry["output_path"])
    entry_run_id = str(uuid.uuid4())

    result = dict(
        entry_run_id=entry_run_id,
        sweep_run_id=run_uuid,
        tool=tool,
        tool_version=entry.get("tool_version"),
        scenario_id=scenario_id,
        run_id=run_id,
        file_variant=variant,
        output_path=str(output_path),
        wall_clock_seconds=None,
        status=None,
        stderr_excerpt=None,
    )

    if "command" not in entry:
        # Tool was already run elsewhere (the lab VM, for EvtxECmd — see
        # module docstring) and its output file handed to us as-is.
        result["status"] = "invoked_externally" if output_path.exists() else "missing_input"
    else:
        cmd = entry["command"] if isinstance(entry["command"], list) else shlex.split(entry["command"])
        timeout = entry.get("timeout_seconds", DEFAULT_TIMEOUT_SECONDS)
        cpu_limit = entry.get("cpu_seconds", DEFAULT_CPU_SECONDS)
        mem_limit = entry.get("memory_bytes", DEFAULT_MEMORY_BYTES)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                timeout=timeout,
                preexec_fn=_resource_limiter(cpu_limit, mem_limit) if sys.platform != "win32" else None,
            )
            result["wall_clock_seconds"] = round(time.time() - t0, 3)
            output_path.write_bytes(proc.stdout)
            result["stderr_excerpt"] = proc.stderr.decode(errors="replace")[:500] or None
            result["status"] = "ok" if proc.returncode == 0 else "crash"
            result["exit_code"] = proc.returncode
        except subprocess.TimeoutExpired as e:
            result["wall_clock_seconds"] = round(time.time() - t0, 3)
            result["status"] = "timeout"
            if e.stdout:
                output_path.write_bytes(e.stdout)
        except FileNotFoundError:
            result["status"] = "missing_tool"

    # Folder/file convention confirmed against the committed data: e.g.
    # data/results/wevtutil-cl-run-001/ledger_wevtutil-cl_run-001.json
    # and data/results-M1/wevtutil-cl-M1-run-001/ledger_wevtutil-cl-M1_run-001.json
    # -- i.e. scenario_id here must be the bare technique(+M-value) id
    # ("wevtutil-cl" or "wevtutil-cl-M1"), NOT the "<scenario_id>-<run_id>"
    # folder name itself.
    scenario_run_dir = results_root / f"{scenario_id}-{run_id}"
    ledger_path = scenario_run_dir / entry.get("ledger_filename", f"ledger_{scenario_id}_{run_id}.json")
    canonical_records = []
    if ledger_path.exists():
        warnings = ledger_integrity_warnings(load_ledger(ledger_path))
        if warnings:
            result["ledger_warnings"] = warnings
    if result["status"] in ("ok", "invoked_externally") and ledger_path.exists():
        adapter = ADAPTERS.get(tool)
        if adapter is not None:
            try:
                kwargs = dict(is_control_run=entry.get("is_control_run", False))
                # Only evtx_dump/velociraptor/evtxecmd adapters accept
                # before_output_path (libevtx's build_canonical_records
                # always returns [] and doesn't take it) -- pass it only
                # when we actually have one, to avoid a TypeError on libevtx.
                if variant == "after" and before_output_path is not None and tool != "libevtx":
                    kwargs["before_output_path"] = before_output_path
                canonical_records = adapter.build_canonical_records(
                    output_path, ledger_path, scenario_id, run_id, variant, **kwargs
                )
            except Exception as e:  # noqa: BLE001 — a parse failure is a result, not a crash of the harness
                result["status"] = "adapter_error"
                result["stderr_excerpt"] = f"{type(e).__name__}: {e}"
    elif result["status"] in ("ok", "invoked_externally"):
        result["status"] = "ledger_missing"

    out_dir.mkdir(parents=True, exist_ok=True)
    records_path = out_dir / f"{entry_run_id}_records.json"
    with open(records_path, "w") as f:
        json.dump(canonical_records, f, indent=2)
    result["records_path"] = str(records_path)
    result["record_count"] = len(canonical_records)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--results-root", type=Path, required=True, help="e.g. data/results-M1 (holds the ledgers)")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    with open(args.manifest) as f:
        manifest = json.load(f)

    run_uuid = str(uuid.uuid4())
    env = environment_record()

    # Match each 'after' entry to its sibling 'before' entry (same tool,
    # scenario_id, run_id) so adapters can detect non-destructive techniques
    # (see base.technique_is_destructive / relabel_if_non_destructive).
    before_by_key = {
        (e["tool"], e["scenario_id"], e["run_id"]): Path(e["output_path"])
        for e in manifest
        if e["file_variant"] == "before"
    }
    results = [
        run_one(
            entry, args.results_root, args.out, run_uuid,
            before_output_path=before_by_key.get((entry["tool"], entry["scenario_id"], entry["run_id"])),
        )
        for entry in manifest
    ]

    args.out.mkdir(parents=True, exist_ok=True)
    run_log_path = args.out / f"run_log_{run_uuid}.json"
    with open(run_log_path, "w") as f:
        json.dump(dict(sweep_run_id=run_uuid, environment=env, manifest_path=str(args.manifest), results=results), f, indent=2)

    by_status = {}
    for r in results:
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    print(f"sweep_run_id={run_uuid}")
    print(f"run log -> {run_log_path}")
    for status, count in sorted(by_status.items()):
        print(f"  {status}: {count}")


if __name__ == "__main__":
    main()

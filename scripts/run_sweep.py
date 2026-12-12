#!/usr/bin/env python3
import csv
import json
import subprocess
import time
from pathlib import Path

ROOT = Path("/home/claude")
TOOLS = ROOT / "tools"
DATA = ROOT / "results-for-analysis"
OUT = ROOT / "recovery-results"
OUT.mkdir(exist_ok=True)

with open(ROOT / "reference_counts.json") as f:
    ref_counts = json.load(f)

TECHNIQUES = ["clear-eventlog-run-001", "invoke-phant0m-run-001", "wevtutil-cl-run-001", "mimikatz-clear-run-003"]
VARIANTS = ["before", "after"]

rows = []

def run(cmd, timeout=60):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, time.time() - t0
    except subprocess.TimeoutExpired as e:
        return -1, e.stdout or b"", e.stderr or b"", time.time() - t0

for tech in TECHNIQUES:
    for variant in VARIANTS:
        f = DATA / tech / f"{variant}_Security.evtx"
        tech_short = tech.rsplit("-run-", 1)[0]
        run_id = "run-" + tech.rsplit("-run-", 1)[1]
        ref_key = f"{tech}/before_Security.evtx" if variant == "before" else f"{tech}/after_Security.evtx"
        if ref_key not in ref_counts:
            # mimikatz keys use the hash-suffixed names in reference_counts.json
            ref_key = [k for k in ref_counts if k.startswith(tech) and variant in k.split("/")[-1].lower()][0] if any(k.startswith(tech) for k in ref_counts) else None
        gt = ref_counts.get(ref_key, {}).get("valid_record_count")
        gt_distinct = ref_counts.get(ref_key, {}).get("record_id_count_distinct")

        outdir = OUT / "evtx_dump" ; outdir.mkdir(parents=True, exist_ok=True)
        libdir = OUT / "libevtx" ; libdir.mkdir(parents=True, exist_ok=True)
        velodir = OUT / "velociraptor" ; velodir.mkdir(parents=True, exist_ok=True)

        base = f"{tech}_{variant}"

        # --- evtx_dump plain ---
        rc, out, err, dt = run([str(TOOLS/"evtx_dump"), str(f)])
        (outdir / f"{base}_plain.xml").write_bytes(out)
        n_records = out.count(b"<Event ") if out else 0
        rows.append(dict(tool="evtx_dump", tool_version="0.16.1", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="plain", reported_record_count=n_records,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3),
                          raw_output_path=str(outdir/f"{base}_plain.xml")))

        # --- evtx_dump --recover-records ---
        rc, out, err, dt = run([str(TOOLS/"evtx_dump"), "--recover-records", str(f)])
        (outdir / f"{base}_recover.xml").write_bytes(out)
        n_records = out.count(b"<Event ") if out else 0
        n_recovered = out.count(b'recovered="true"') if out else 0
        rows.append(dict(tool="evtx_dump", tool_version="0.16.1", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="recover-records", reported_record_count=n_records,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3), notes=f"recovered=true count: {n_recovered}",
                          raw_output_path=str(outdir/f"{base}_recover.xml")))

        # --- libevtx evtxinfo ---
        rc, out, err, dt = run(["evtxinfo", str(f)])
        (libdir / f"{base}_evtxinfo.txt").write_bytes(out + b"\n--STDERR--\n" + err)
        text = out.decode(errors="replace")
        rows.append(dict(tool="libevtx", tool_version="20181227-2.1build1 (apt)", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="evtxinfo", reported_record_count=None,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3), notes=text.replace("\n"," | ")[:500],
                          raw_output_path=str(libdir/f"{base}_evtxinfo.txt")))

        # --- libevtx evtxexport (active records) ---
        rc, out, err, dt = run(["evtxexport", "-m", "items", str(f)])
        (libdir / f"{base}_evtxexport_items.txt").write_bytes(out + b"\n--STDERR--\n" + err)
        n_records = out.count(b"Record: ")
        rows.append(dict(tool="libevtx", tool_version="20181227-2.1build1 (apt)", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="evtxexport-items", reported_record_count=n_records,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3),
                          raw_output_path=str(libdir/f"{base}_evtxexport_items.txt")))

        # --- libevtx evtxexport (recovered records) ---
        rc, out, err, dt = run(["evtxexport", "-m", "recovered", str(f)])
        (libdir / f"{base}_evtxexport_recovered.txt").write_bytes(out + b"\n--STDERR--\n" + err)
        n_records = out.count(b"Record: ")
        rows.append(dict(tool="libevtx", tool_version="20181227-2.1build1 (apt)", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="evtxexport-recovered", reported_record_count=n_records,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3),
                          raw_output_path=str(libdir/f"{base}_evtxexport_recovered.txt")))

        # --- velociraptor carve_evtx ---
        vql = f"SELECT System.EventRecordID AS id, System.Recovered AS recovered FROM carve_evtx(filename='{f}', accessor='file')"
        rc, out, err, dt = run([str(TOOLS/"velociraptor"), "query", "--format=jsonl", vql], timeout=90)
        (velodir / f"{base}.jsonl").write_bytes(out)
        n_lines = len([l for l in out.decode(errors="replace").splitlines() if l.strip()])
        rows.append(dict(tool="velociraptor", tool_version="0.77.4", technique=tech_short, run_id=run_id,
                          file_variant=variant, mode="carve_evtx", reported_record_count=n_lines,
                          ground_truth_record_count=gt, parse_errors=err.decode(errors="replace")[:300],
                          exit_code=rc, wall_clock_seconds=round(dt,3),
                          raw_output_path=str(velodir/f"{base}.jsonl")))

        print(f"{tech}/{variant}: ground_truth={gt} | evtx_dump_plain={rows[-6]['reported_record_count'] if len(rows)>=6 else '?'}")

fieldnames = ["tool","tool_version","technique","run_id","file_variant","mode","reported_record_count",
              "ground_truth_record_count","parse_errors","exit_code","wall_clock_seconds","notes","raw_output_path"]
with open(OUT / "run_log.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)

print(f"\n{len(rows)} rows written to {OUT/'run_log.csv'}")

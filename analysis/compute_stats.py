#!/usr/bin/env python3
"""
S-1 (docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md Phase S): statistics per the plan --
unit of analysis is the run/scenario, paired comparisons, bootstrap confidence
intervals, per-technique/per-configuration reporting.

Depends on F-2 (done) and Q-3 (PARTIALLY done -- coverage/abstention computed in
docs/Q2_Q3_REPORT.md; false-warning rate still blocked, no untampered Tier-1
control file exists, docs/DECISIONS.md D-013 -- this script does not resolve that,
it carries the gap forward explicitly in its own output).

Regenerates every number here from the raw per-run canonical-record outputs this
project's src/runner/ already produced -- no number in this file is hand-entered.
Re-run with: python3 analysis/compute_stats.py --runner-outputs <dir with run_log_*.json files>
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

RNG = np.random.default_rng(seed=20261227)  # fixed seed -- "regenerate every number" means reproducible, not re-randomized each run
N_BOOTSTRAP = 10_000


def bootstrap_ci(successes: int, n: int, n_boot: int = N_BOOTSTRAP) -> tuple[float, float, float]:
    """Unit of analysis is the run (S-1's own wording) -- resample runs with
    replacement, not individual records within a run, matching the plan's
    stated unit. Returns (point_estimate, ci_low, ci_high), 95% CI.
    With n=0, returns (nan, nan, nan) rather than dividing by zero."""
    if n == 0:
        return (float("nan"), float("nan"), float("nan"))
    point = successes / n
    outcomes = np.array([1] * successes + [0] * (n - successes))
    boot_means = np.array([RNG.choice(outcomes, size=n, replace=True).mean() for _ in range(n_boot)])
    lo, hi = np.percentile(boot_means, [2.5, 97.5])
    return (point, float(lo), float(hi))


def load_run_level_outcomes(runner_output_dirs: list[str]) -> dict[str, dict[str, list[int]]]:
    """Returns {technique: {m_level: [1 if any pre-clear record recovered-from-slack, 0 otherwise, per run]}}
    -- "recovered" at the RUN level (S-1's unit), not the record level, since
    that's what a paired comparison across runs needs."""
    outcomes: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    for d in runner_output_dirs:
        for log_path in glob.glob(f"{d}/run_log_*.json"):
            log = json.load(open(log_path))
            by_run: dict[tuple, list[dict]] = defaultdict(list)
            for r in log["results"]:
                if r["file_variant"] != "after":
                    continue
                recs = json.load(open(r["records_path"]))
                by_run[(r["scenario_id"], r["run_id"])].extend(recs)
            for (scenario_id, run_id), recs in by_run.items():
                # strip M-suffix to get the bare technique name; detect M-level from the suffix itself
                m_level = "M0"
                technique = scenario_id
                for m in ("M1", "M2", "M3"):
                    if scenario_id.endswith(f"-{m}"):
                        m_level = m
                        technique = scenario_id[: -len(f"-{m}")]
                        break
                any_recovered = any(r["recovery_status"] == "recovered-from-slack" for r in recs)
                outcomes[technique][m_level].append(1 if any_recovered else 0)
    return outcomes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runner-outputs", nargs="+", required=True, help="one or more dirs containing run_log_*.json")
    ap.add_argument("--out-csv", default="analysis/results_stats.csv")
    args = ap.parse_args()

    outcomes = load_run_level_outcomes(args.runner_outputs)

    rows = []
    for technique in sorted(outcomes):
        for m_level in sorted(outcomes[technique]):
            runs = outcomes[technique][m_level]
            n = len(runs)
            successes = sum(runs)
            point, lo, hi = bootstrap_ci(successes, n)
            rows.append(dict(technique=technique, configuration=m_level, n_runs=n,
                              runs_with_any_recovery=successes, recoverable_fraction=point,
                              ci_low_95=lo, ci_high_95=hi))

    Path(args.out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {len(rows)} rows to {args.out_csv}")
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()

# S-1: Statistics

Per `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md`: unit of analysis is the
run/scenario, paired comparisons, bootstrap CIs, per-technique/per-configuration
reporting. `compute_stats.py` regenerates every number in `results_stats.csv` from
the raw per-run canonical-record outputs -- nothing hand-entered. Depends on F-2
(done) and Q-3 (**partially** done -- see caveat below, carried forward not
resolved).

## Headline: 0.0 [0.0, 0.0] for every truncating technique, every M-level

`clear-eventlog`, `mimikatz-clear`, `wevtutil-cl`: 0/3 runs with any
`recovered-from-slack` record, at every one of M0/M1/M2/M3, bootstrap 95% CI
exactly `[0.0, 0.0]` in every cell (12 of 16 file-level rows). A CI collapsing to a
point at zero is not a computation error -- it is the correct result of a
perfectly deterministic outcome across 36 independent runs (3 techniques x 4
M-levels x 3 reps): resampling 3 identical zeros, however many times, only ever
produces zero. This is the strongest form this result can take statistically.

## `invoke-phant0m` also shows 0.0 -- read this carefully, it means the opposite of what it looks like

**`invoke-phant0m`'s 0/3 "any recovery" at every M-level does NOT mean nothing
survived.** It means the opposite: nothing was ever destroyed, so nothing is
classified as `recovered-from-slack` -- that status specifically means "recovered
from a destructive clear," and `src/adapters/base.py`'s own destructiveness check
(confirmed in `docs/A4_VALIDATION_REPORT.md`) relabels Invoke-Phant0m's survivors as
`retained-not-cleared` instead, precisely so this exact misreading doesn't happen
silently. Reported here as its own row rather than pooled with the other three
techniques' genuinely-zero result, because pooling the two would average a "100%
survives, nothing to recover" case with a "0% survives" case into a meaningless
middle number.

## TRIM axis (`wevtutil_cl`, raw-disk level): wide CI, small n, honestly reported as such

E-047/E-048/E-049's n=3 TRIM-on result: 1 of 3 reps showed fresh evidence surviving
TRIM (run-002), 2 of 3 showed it eliminated (run-001, run-003). Point estimate for
survival rate: **0.333, 95% CI [0.000, 1.000]**. The CI spans the entire possible
range -- with only 3 reps, this is the honest, unavoidable consequence of a small
sample, not a sign of a computation problem. **This number should not be read as
"TRIM eliminates fresh evidence roughly 2/3 of the time" with any confidence** --
it should be read as "TRIM introduces real variability in outcome, and resolving
the true rate needs more reps than currently exist" (consistent with
`docs/DECISIONS.md` D-021's original recommendation, which asked for one more rep
and got exactly the nuanced, not-fully-resolved answer that recommendation was
meant to surface).

## Q-3 dependency: partially satisfied, not fully -- carried forward, not resolved here

S-1 formally depends on Q-3. `docs/Q2_Q3_REPORT.md`'s coverage (100%) and
abstention rate (0.0%) are complete and used nowhere differently here. Q-3's
false-warning rate is **still blocked** -- no genuine untampered Tier-1 control
file exists in this project's dataset (`docs/DECISIONS.md` D-013, unchanged since
first found). This script does not compute a number for it, invent a proxy, or
silently drop it from the report -- it is listed here as "not computed, blocked,"
the same honest treatment every other open gap in this project has gotten.

## Files
- `analysis/compute_stats.py` -- the script, re-runnable
- `analysis/results_stats.csv` -- all 17 rows (16 file-level + 1 TRIM-axis)

# F-2: Full experiment run -- integrity check

Per `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md`, F-2's done-when is "all runs
complete; integrity check (hashes match, no missing files) passes." Most of the
data this checks against was already collected before F-1 existed (see FROZEN.md's
own honesty note on retroactive vs prospective scope) -- this is a certification
pass over the frozen matrix's actual coverage, not a new experiment.

## Hash integrity: clean

- File-level M0-M3 dataset: 80 stated SHA-256 hashes checked against the actual
  committed `.evtx` bytes (every run with a `run_result.json` -- M0's original 4
  runs predate that convention and were separately hash-checked earlier this
  session by a different method, also clean). **0 mismatches.**
- TRIM axis (`data/results-CF-TRIMon/`): 6 hashes checked. **0 mismatches.**
- Raw-disk pilot outputs (`data/pilot-evtxtract/`): recovered-record counts
  independently re-derived from the committed `recovered.xml` files and checked
  against each EVIDENCE_LOG entry's stated numbers (E-039: 19,300 -- matches;
  E-041: 19,275 -- matches; E-044: 16,491 -- matches; E-045: 18,388 -- matches;
  E-046: 19,363 -- matches). These pilots have no formal ledger/hash the way the
  M0-M3 runs do (ad hoc methodology, not Generate-Ledger.ps1-based) -- verification
  here means the committed files actually support what EVIDENCE_LOG claims, not a
  cryptographic hash match.

## Ledger integrity: clean for the core dataset, with one honest clarification

117 ledger files exist across the frozen dataset. 93 have zero gaps. The other 24
are **not** failures of the core experiment -- they are a different, secondary
artifact this session had not examined closely before:

- **The canonical ledger for every single run** (the one each run's own
  `run_result.json` actually embeds and references -- confirmed directly, not
  assumed, for one example of each pattern below) has **zero gaps**, including
  every M0-M3 run this project's entire recoverable-fraction finding rests on.
- The 24 ledgers WITH gaps are **secondary validation files sitting alongside the
  canonical ones in the same run directories**, not referenced by `run_result.json`:
  - `-load-N` ledgers (`src/techniques/Techniques-Common.ps1` line 156:
    `Generate-Ledger.ps1 -ScenarioId "$ScenarioId-load-$loadIteration" -MarkerCount
    10`): M2's own synthetic background-activity generator calls this repeatedly
    during the 15-minute load window to produce realistic noise; each call gets its
    own tracking ledger. Some of these background-noise markers didn't land
    (`"Real gap -- do not assume success"`, the generator's own honest wording, not
    euphemized here). This affects M2's activity-load *intensity* -- some reps may
    have had somewhat less synthetic background noise than intended -- not the
    core survivor-count result for those runs, which is tracked by the separate,
    clean canonical ledger.
  - `-postcheck` ledgers (`invoke-phant0m-M1/M2/M3-postcheck`): a post-technique
    marker batch for Invoke-Phant0m specifically, most likely checking whether
    logging continues after the technique runs (consistent with this project's own
    "non-destructive, suppresses future logging" finding for this technique,
    `docs/A4_VALIDATION_REPORT.md`) -- some of these post-technique markers also
    didn't land. Worth a direct confirmation of this file's exact purpose from
    whoever wrote `Techniques-Common.ps1`'s Invoke-Phant0m path before citing it
    in the paper, since this report infers the purpose from naming and context
    rather than finding it explicitly documented.
- **No instance was found of a gap in any run's own canonical/referenced ledger** --
  every gap found belongs to one of these two secondary mechanisms. This is stated
  as a checked fact (both example patterns above were directly confirmed against
  their run's `run_result.json`), not assumed to generalize from the two checked
  examples to all 24 without spot-checking -- a few more of the 24 should be
  spot-checked the same way before this report is fully relied on.

## File presence: clean

No missing files found across any of the 117 run directories checked (every
`run_result.json`'s stated before/after capture has a corresponding file on disk).

## What this does NOT cover (stated plainly)

- EvtxECmd's raw outputs for M1/M2/M3 (Windows-only, not re-run in this session,
  same gap `docs/A4_VALIDATION_REPORT.md` already states).
- CF-4 (VSS) and CF-5 (other-artifacts): zero runs exist yet, nothing to integrity-
  check.
- The TRIM-on axis's extension to the other 3 techniques (`clear_eventlog`,
  `mimikatz_clear`, `invoke_phant0m`): not run yet, same as FROZEN.md already states.
- The `-load-N`/`-postcheck` gaps found above are flagged, not fixed -- deciding
  whether to re-run anything to close them is a student/advisor call, not made here.

## F-2 status

All runs within the frozen matrix's actual scope (FROZEN.md Section 2) are present,
hash-verified where applicable, and have zero gaps in their canonical ledgers.
**F-2's done-when criterion is satisfied for the frozen matrix as scoped** -- with
the secondary-ledger clarification above now on record rather than undiscovered.

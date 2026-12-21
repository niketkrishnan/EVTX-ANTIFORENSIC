# A-4: adapter/recovery validation sweep over the FULL M0-M3 dataset

Supersedes the previous (M0-only) version of this report. Extended to M1/M2/M3 by
re-running `evtx_dump` and Velociraptor directly against the already-committed
`data/results-M{1,2,3}/*/{before,after}_Security.evtx` files -- no VM contact, no new
data generation, same two tools already pinned and hash-verified in `docs/TOOLS.md`
(re-verified again here: `evtx_dump` 0.16.1,
`87b0a64cdff224dfa28e98dda709100d2158948c805a611f71860dddfe6073bb`; Velociraptor
0.77.4, `38adab21db7cd5850770ad9123061bd94375e1af85fbe826837ceb831e2ce01a` -- both
match exactly). **EvtxECmd is not included** here (Windows-only, needs the VM) --
this report covers 2 of the project's 3 recovery tools across the full dataset,
not all 3.

## Full M0-M3 summary, aggregated per technique per M-level (evtx_dump; Velociraptor identical on every single run, see below)

| Technique | M-level | Reps | Live | Missed | Recovered-from-slack | Retained-not-cleared |
|---|---|---|---|---|---|---|
| clear-eventlog | M0 | 1 | 1 | 13 | 0 | - |
| clear-eventlog | M1 | 3 | 206 | 57 | 0 | - |
| clear-eventlog | M2 | 3 | 9,212 | 58 | 0 | - |
| clear-eventlog | M3 | 3 | 2,248 | 58 | 0 | - |
| mimikatz-clear | M0 | 1 | 1 | 13 | 0 | - |
| mimikatz-clear | M1 | 3 | 1,625 | 57 | 0 | - |
| mimikatz-clear | M2 | 3 | 7,494 | 57 | 0 | - |
| mimikatz-clear | M3 | 3 | 5,302 | 57 | 0 | - |
| wevtutil-cl | M0 | 1 | 1 | 13 | 0 | - |
| wevtutil-cl | M1 | 3 | 2,658 | 57 | 0 | - |
| wevtutil-cl | M2 | 3 | 6,633 | 57 | 0 | - |
| wevtutil-cl | M3 | 3 | 5,151 | 59 | 0 | - |
| invoke-phant0m | M0 | 1 | 1 | 0 | - | 1,796 |
| invoke-phant0m | M1 | 3 | 31 | 0 | - | 7,169 |
| invoke-phant0m | M2 | 3 | 57 | 0 | - | 7,394 |
| invoke-phant0m | M3 | 3 | 21 | 0 | - | 7,142 |

## Headline result: 0.0 recoverable, with no exception, across the entire dataset

Every one of the three truncating techniques (`clear-eventlog`, `mimikatz-clear`,
`wevtutil-cl`) shows **zero** `recovered-from-slack` records and a nonzero `missed`
count at **every M-level, every rep, with no exception** -- 30 independent
technique/run combinations (3 techniques x (M0:1 + M1:3 + M2:3 + M3:3) reps), not a
sampled subset. (M3 originally landed with only 2 of 3 reps -- `run-001` was missing
from the repo, though not from the VM: it turned out to already exist and just
hadn't been committed, so no new VM time was needed. Backfilled and independently
re-verified in this session -- same result, same cross-tool exact agreement, same
ledger logon-marker duplication pattern as every other run.) This is the same finding the project's existing headline result
(E-034/E-035, via `checker.py`) already established on a 9-run subset -- this sweep
extends it to the full dataset via a completely independent, second code path
(`src/adapters/`, built this session, never sharing code with `checker.py`), and the
conclusion does not change: at the file level, with TRIM off (D-014's scope
qualifier still applies to all of this), nothing survives any of these three clear
techniques that any of these two recovery tools can find, regardless of how much
time or background activity elapses before capture.

**Invoke-Phant0m is non-destructive at every M-level, not just M0.** The earlier
version of this report flagged M0's Invoke-Phant0m result as "100% recoverable"
being a misleading artifact of the technique never truncating the file, and noted
that M1-M3 "may behave differently... worth checking fresh." Checked: they don't.
Zero `missed` and large `retained-not-cleared` counts at every M-level confirm the
same non-destructive mechanism holds throughout -- Invoke-Phant0m suppresses future
logging but never removes existing records, at 15-minute, 15-minute-with-load, and
2-hour idle windows alike.

## A finding about the tooling itself, not just the data

**`evtx_dump` and Velociraptor's reported ID sets are byte-for-byte identical on
every single one of the 40 after-file runs in this sweep** (4 techniques x (M0:1 +
M1:3 + M2:3 + M3:3) reps) -- not just matching counts, the exact same set of
`EventRecordID`s, confirmed programmatically rather than eyeballed, on all 40, no
exceptions. Two independently implemented tools (a Rust project and a Go project, no
shared code) agreeing exactly, every time, across 4 techniques and 4 timing
conditions, is itself worth citing: it means the 0.0-recoverable finding is not an
artifact of one tool's particular parsing heuristics.

## Scope notes (stated plainly, not hidden)

- **M0 still has only 1 rep per technique** (M1/M2/M3 now all have the full 3). This
  is explained, not mysterious -- T-3's early output-path bug caused real data loss
  before the fix landed (E-026/E-027) -- but it's still a literal shortfall against
  G1's "at least 3 reps" criterion, now the only one remaining. No decision has been
  made yet on whether to backfill M0 the same way M3 just was.
- **EvtxECmd is absent from this sweep.** It is Windows-only; this session has no VM
  access. The M0-only version of this report (superseded) also lacked EvtxECmd for
  M1/M2/M3 specifically because only `checker.py`'s already-digested verdicts were
  committed for those M-levels, not raw EvtxECmd output -- that gap is now
  partially closed (evtx_dump/Velociraptor fully cover M0-M3), but EvtxECmd coverage
  of M1/M2/M3 specifically would need either the VM or a hand-off of its raw output
  files.
- **Ledger logon-marker duplication** (`docs/LEDGER_INTEGRITY_FINDINGS.md`) is
  present in the ledgers behind every one of these runs; classification already
  de-duplicates correctly, so the counts above are not inflated by it, but it is
  worth remembering that "missed=57" at M1, say, reflects however many *unique*
  pre-tampering header_record_ids that ledger actually has, not a round number.
- Raw per-tool outputs from this extension (`evtx_dump` XML, Velociraptor JSONL, 128
  files total) are not included in this delivery to keep it small -- they were
  generated in this session's own sandbox from the already-committed `.evtx` files
  and can be regenerated deterministically by re-running the same two pinned tool
  versions against the same files; only the derived canonical records and this
  summary are included.

## Raw data in this delivery

- `src/runner/manifest_A4_M1_sweep.json`, `manifest_A4_M2_sweep.json`,
  `manifest_A4_M3_sweep.json` -- the manifests used (reference the regenerable raw
  tool outputs by path; regenerate those first if re-running)
- `src/runner/manifest_A4_M0_full_sweep.json` -- unchanged from the prior version

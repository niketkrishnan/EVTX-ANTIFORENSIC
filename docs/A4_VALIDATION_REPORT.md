# A-4: adapter/recovery validation sweep over the M0 Phase T captures

Produced by `src/runner/run_adapters.py` against `src/runner/manifest_A4_M0_full_sweep.json`
(all 4 M0 techniques x before/after x evtx_dump/Velociraptor/EvtxECmd = 24 entries,
all `invoked_externally` -- no tool was re-run, every output file is the one already
committed to the repo). Updated after fixing two issues the first pass of this sweep
surfaced (see "Two things fixed" below) -- this version's numbers supersede the
report's original revision.

## Recoverable fraction per technique, per tool (M0, `after` file only)

| Technique | evtx_dump | Velociraptor | EvtxECmd | ledgered pre-tampering events (de-duplicated) |
|---|---|---|---|---|
| clear-eventlog (run-001) | 0.0 | 0.0 | 0.0 | 13 |
| wevtutil-cl (run-001) | 0.0 | 0.0 | 0.0 | 13 |
| mimikatz-clear (run-003) | 0.0 | 0.0 | 0.0 | 13 |
| invoke-phant0m (run-001) | n/a -- not a clearing technique on this run | n/a | n/a | 1796 |

`recoverable_fraction` = (ledgered events classified `recovered-from-slack`) /
(ledgered events classified `recovered-from-slack` + `missed`). All three tools
agree with each other exactly on every technique -- a useful cross-check against
C5's own cross-tool agreement finding, reached by a completely independent code
path.

**Headline, usable result:** on clear-eventlog, wevtutil-cl and mimikatz-clear, all
13 ledgered pre-tampering events are `missed` by all three independent tools (0.0
recoverable). This corroborates `docs/EVIDENCE_LOG.md` E-034/E-035 via an
independent code path.

## Two things fixed after the first pass of this sweep

**1. Invoke-Phant0m's events were never recoverable, because they were never
removed.** The first version of this report listed Invoke-Phant0m's
`recoverable_fraction` as 1.0 across all three tools. That number was real but
misleading. Checking evtx_dump's raw before/after record counts directly: the
before-file has IDs 1-1796, the after-file has IDs 1-1797 -- exactly one new record
appended, nothing removed. Phant0m's documented mechanism (killing the EventLog
service's logging thread to suppress *future* events) doesn't touch existing
records the way `wevtutil cl` does. The schema and adapters now have an explicit
step for this (docs/SCHEMA.md "Status classification rule" step 6,
`base.technique_is_destructive` / `relabel_if_non_destructive`): when a before-file
is available and shows nothing was truncated, the status is `retained-not-cleared`,
not `recovered-from-slack`. Re-run with the fix: all 1796 of Invoke-Phant0m's
events now correctly show `retained-not-cleared`, and `recoverable_fraction` is
reported as n/a for this run rather than a misleading 1.0 -- **this run of
Invoke-Phant0m should not be cited as having any bearing on recoverability**; it
simply never cleared anything. (M1-M3 Invoke-Phant0m runs, once available, may
behave differently under activity load / longer idle windows and are worth
checking fresh rather than assuming the same result.)

**2. The duplicate-ID gap isn't a one-off -- it's in all four M0 ledgers.** The
original version of this report noted one duplicate `header_record_id` in the
wevtutil-cl ledger as a minor oddity. Running the fixed sweep with
`ledger_integrity_warnings()` wired into the runner's logging surfaced the same
pattern in **all four** M0 ledgers:

| Ledger | Duplicated header_record_id | Marker IDs involved |
|---|---|---|
| clear-eventlog-run-001 | 1690 | `...-0001-logon` / `...-0002-logon` |
| wevtutil-cl-run-001 | 1698 | `...-0001-logon` / `...-0002-logon` |
| mimikatz-clear-run-003 | 1695 | `...-0001-logon` / `...-0002-logon` |
| invoke-phant0m-run-001 | 1721 | `...-0001-logon` / `...-0002-logon` |

Every single M0 ledger has exactly one duplicate, and it's always the same shape:
the two logon markers resolve to the same real Windows event (same timestamp, same
message). That consistency across all four independent runs points to a systemic
timing issue in `Generate-Ledger.ps1`'s logon-marker generation -- most likely the
two logon markers are requested too close together in time for a second, distinct
logon event to actually occur between them, so `Get-WinEvent` returns the same
existing record for both. Classification isn't affected (IDs are de-duplicated
before use either way), but this is worth checking against the M1/M2/M3 ledgers
once available, and possibly fixing in the generator itself -- not attempted here,
since that's PowerShell/generator territory, outside this build's scope.

## Raw data in this delivery

- `src/runner/manifest_A4_M0_full_sweep.json` -- the 24-entry manifest
- Re-run with: `python3 src/runner/run_adapters.py --manifest src/runner/manifest_A4_M0_full_sweep.json --results-root data/results --out <your-out-dir>`
- Ledger warnings appear in the run log's `results[].ledger_warnings` field per entry

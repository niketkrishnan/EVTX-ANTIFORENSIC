# Ledger integrity sweep: logon-marker duplication across M0/M1/M2

Found while idle (no VM contact, no repo writes) using `base.ledger_integrity_warnings()`
against every ledger already committed to the repo as of the Dec 18 M2 commit. Not a
code change — a data-quality finding about `Generate-Ledger.ps1`'s output, surfaced
for awareness before it affects anything built on top of the ledgers.

## What's wrong

Every M0/M1/M2 ledger checked (14 of 14) has at least one `header_record_id` claimed
by more than one distinct `marker_id` in `pre_tampering_events` — always the "logon"
category, always identical timestamps and message text across the duplicates. This
is NOT the Windows event log containing a duplicate record; it's the ledger
*generator* asking `Get-WinEvent` for N separate logon markers and getting the same
already-existing logon event back N times, because no new, distinct logon actually
occurred between captures.

Severity escalates sharply from M0 to M2:

| Ledger | Distinct markers claimed | Actually distinct events | 
|---|---|---|
| M0 (all 4 techniques) | 2 | 1 |
| M1 (all techniques, incl. a 3rd M1 invoke-phant0m postcheck ledger with 1 event, clean) | 3 | 1 |
| M2 `invoke-phant0m-M2-load-{1,2,3}` | **10** | **1** |
| M2 (other techniques) | 3 | 1 |

The three M2 "load" ledgers are the extreme case: all 10 of their `pre_tampering_events`
entries are the *exact same* real event (same `header_record_id`, same
`time_created_utc` down to the fractional second, same message). These three ledger
files currently claim 10 ground-truth logon markers each but contain exactly 1.

## Why this didn't corrupt anything already in the paper

Checked directly, not assumed: `docs/EVIDENCE_LOG.md`'s headline survivor counts
(E-028's 61, E-030's 0, etc.) come from the independent byte-level reference-counter
scan over raw record signatures, not from counting `pre_tampering_events` in the
ledger JSON. `scripts/checker.py` only ever reads the ledger for
`max(header_record_id)` (the clear boundary), never for a total count. So nothing
already published is affected.

What IS affected: anything that treats a ledger's `pre_tampering_events` length as a
meaningful "N ground-truth events for this run" figure. That includes this session's
own A-4 validation report (already de-duplicates via a `set()`, so its own numbers
are correct, but the *claimed* ledger size next to them would be misleading if taken
at face value) and any future script that counts ledger entries directly.

## Likely cause (not fixed here — PowerShell/generator territory)

`Generate-Ledger.ps1`'s logon-marker step most likely issues its `Get-WinEvent` query
immediately, without first forcing a new, distinct logon to occur, and without
checking that the returned event differs from the previous marker's. For the M2
"load" scenario specifically (10 markers requested back-to-back under activity load,
presumably on a tight loop) there may never be a real intervening logon at all in that
window.

## Also checked while at it: file-hash integrity (clean)

Also checked precisely which `category` the duplicated markers fall under across
every ledger (not just spot-checked): **all 68 duplicate-category occurrences across
M0/M1/M2 are `logon`** — `process_creation`, `account_management`, `service_install`,
`scheduled_task` and every other marker category are never affected. This narrows the
bug specifically to the logon-marker generation step, not the marker system in
general.

Separately, every M1/M2 `run_result.json` states a SHA-256 and byte size for its
before/after `.evtx` capture. Recomputed the actual hash of all 12 committed capture
files (`.evtx` files are committed directly, no Git LFS) against the stated values:
**0 mismatches**. No silent corruption from the VM-to-repo transfer or from the Dec
18 commit/rewrite. (M0 has no `run_result.json` and so no stated hash to check
against — nothing to flag there, just nothing to verify either.)

## Recommendation (not acted on — your/advisor call)

Before relying on ledger-based "N distinct logon markers" as a metric anywhere:
either (a) have `Generate-Ledger.ps1` verify each new marker's `header_record_id`
differs from the previous one before accepting it (retry or force a real logon if
not), or (b) treat `pre_tampering_events` counts as upper bounds and always
de-duplicate by `header_record_id` before using them (which is what
`src/adapters/base.ledger_pretampering_ids()` already does). Worth a quick look at
whether `docs/LEDGER_SCHEMA.md`'s own documentation of the marker-generation process
should note this as a known limitation.

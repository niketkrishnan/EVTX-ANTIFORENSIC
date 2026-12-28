# F-1: Freeze

Per `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md`, F-1 depends on G2 (done), CF-2
(done per D-018's reframing, matured by the TRIM axis n=3 result, E-047-E-049), and
V-2 (done, `docs/DRIFT.md`). Not CF-1/CF-3/CF-4/CF-5 -- those are not in F-1's
dependency list, so this freeze does not wait on them.

**Drafted by the Advisor (Claude, chat), not yet committed+tagged.** F-1's own
done-when criterion is "Committed and tagged" -- this document needs student/human-
advisor review before that happens, same as every other gate/decision this session
has produced pending sign-off.

## An honest note on timing, before anything else

`docs/DESIGN.md` Section 5.7 says to "freeze metric definitions, case questions and
the technique/configuration matrix... before the main run." That has not literally
happened here -- M0 through M3, the raw-disk pilot (E-039 through E-046), and the
TRIM axis (E-047 through E-049) were all run before this document exists. This freeze
is therefore **retroactive ratification for data already collected, not prospective
pre-registration for it** -- worth stating plainly rather than letting the word
"frozen" imply an ex-ante design this project didn't follow for that part. What this
freeze CAN still do prospectively, genuinely before running: the case-question /
consequence-accuracy evaluation (5.6) below, which has not been run against any of
this project's data yet, and any future CF-4/CF-5/additional-TRIM-rep work, which is
still open. Section 10/13 of `docs/DESIGN.md` and a Q1 submission's threats-to-
validity section should both say this directly, not imply otherwise.

## 1. Technique list (final, all 4 -- not just the two "priority" techniques CF-1 originally named)

1. `wevtutil cl` (`wevtutil_cl`)
2. PowerShell `Clear-EventLog` API (`clear_eventlog` in this repo's naming)
3. Mimikatz `event::clear` (`mimikatz_clear`)
4. Invoke-Phant0m (`invoke_phant0m`) -- note: confirmed non-destructive at the file
   level across all 12 of its file-level runs (`retained-not-cleared`,
   `docs/A4_VALIDATION_REPORT.md`) -- it does not clear the log at all, it
   suppresses future logging. Reported as its own category, not pooled with the
   other three's "did the clear destroy evidence" framing.

## 2. Configuration matrix (as actually run, not as originally proposed)

| Axis | Levels actually tested | Reps |
|---|---|---|
| Elapsed time / activity (file-level) | M0 (immediate), M1 (15min idle), M2 (15min + activity load), M3 (2hr idle) | 3 reps x 4 techniques x 4 levels = 48 (`docs/A4_VALIDATION_REPORT.md`) |
| TRIM pass-through (raw-disk level) | off (baseline, E-039-E-046, all 4 techniques, n=1-2) / on (E-047-E-049, `wevtutil_cl` only, n=3) | TRIM-on axis currently `wevtutil_cl` only -- the other 3 techniques have TRIM-off raw-disk data but no TRIM-on rep yet |
| Disk type | virtual (VirtualBox VDI, SATA, SSD-emulated) only | n/a -- `docs/LIMITATIONS.md` (CF-3) documents why, no physical SSD available |
| VSS / other-artifact axes (CF-4/CF-5) | not run | 0 -- specced (`docs/HANDOFF_CF4-VSS-FEASIBILITY.md`, `docs/HANDOFF_CF5-OTHER-ARTIFACTS.md`), execution still open |

**What is and isn't in this freeze**: the file-level M0-M3 matrix (all 4 techniques)
and the TRIM-on/off axis (so far `wevtutil_cl` only) are frozen as the core
evaluation. CF-4/CF-5 remain explicitly open, non-blocking additions -- if run
later, they extend this freeze with an amendment noting the addition, rather than
being silently folded in as if always planned at this scope.

## 3. Metric definitions (DESIGN.md 5.5, mapped to what's actually implemented)

- **Recoverable fraction** = (ledgered pre-clear records found as `recovered-from-
  slack`/`recovered-from-unallocated`/`recovered-from-vss`) / (same + `missed`),
  per technique/configuration. Implemented: `src/adapters/base.py::summarize`-style
  logic in `docs/A4_VALIDATION_REPORT.md`; for raw-disk runs, the marker-recovery
  counts in E-039 through E-049.
- **False-recovery rate** (claimed recovery not matching the ledger) -- not yet
  separately measured as its own metric; every recovery claim so far has been
  checked against the ledger's `header_record_id` set directly (e.g. E-047's
  "LEDGER-MARKER" text-match confirms a recovered record really is a ledgered one,
  not a false positive), so this rate has implicitly been 0 throughout, but has not
  been reported as a named, standalone statistic anywhere yet.
- **Silent-miss rate** (evidence present on disk but not surfaced, no warning) --
  this is close to the `missed` status but not identical: `missed` in this
  project's schema means "this tool's own reported ID set does not contain this
  ledgered event," which does not yet distinguish "the evidence was never on disk"
  from "it was on disk but the tool silently failed to surface it." Closing that
  distinction needs byte-level ground truth (the project's own reference-record
  counter, used in `scripts/checker.py`'s C5 work) cross-referenced per the
  `src/checker/` taxonomy's `Pre-clear evidence found` vs the per-adapter `missed`
  status -- not yet done as a named, standalone metric either.
- **Explicit-failure/warning rate** -- tool crash/timeout/hang rate, already logged
  per-run by `src/runner/run_adapters.py`'s `status` field (`ok`/`timeout`/`crash`/
  `missing_tool`/etc.) -- 0 across every run in `docs/A4_VALIDATION_REPORT.md`'s
  dataset so far (no tool has crashed or timed out on any committed run).
- **Version-delta rate** -- `docs/DRIFT.md` (V-2): no delta in normal-mode parsing
  for either tool pair tested; a categorical capability gap for evtx_dump's
  recovery mode (old build lacks the flag entirely); EvtxECmd's old-build recovery
  gap is changelog-inferred, not flag-confirmed (open item, noted in DRIFT.md).
- **Consequence accuracy** (does recovered evidence answer a fixed investigation
  question correctly) -- **not yet run against any data.** Case questions below are
  newly defined for this purpose; this is the one metric that is genuinely frozen
  prospectively, not retroactively, per this document.
- **Checker false-warning rate, coverage, abstention rate (Tier 1 control files)**
  -- coverage (100%) and abstention rate (0%) computed in `docs/Q2_Q3_REPORT.md`
  across the full 48-run dataset. False-warning rate specifically needs a genuine
  untampered Tier-1 control file, which does not exist in this project's dataset
  yet (`docs/DECISIONS.md` D-013's original finding, still true) -- remains
  blocked, not computed.

## 4. Case questions (DESIGN.md 5.6) -- newly defined here, answer keys from the ledger schema, not yet evaluated against any tool output

Each question is answered deterministically from a run's own ledger
(`docs/LEDGER_SCHEMA.md`), independent of what any recovery tool reports --
evaluating "consequence accuracy" means checking whether a tool's recovered output
would let an investigator answer each question the same way the ledger does.

1. **CQ-1**: "Did the marker event with the highest `header_record_id` in
   `pre_tampering_events` occur before the technique's clear action?" Answer key:
   always yes, by construction of the ledger (every `pre_tampering_events` entry
   predates the clear by definition) -- a sanity-check question every tool should
   get right if it recovers that record at all, since a wrong answer here would mean
   a tool reported a ledgered pre-clear record with a timestamp/ordering that
   contradicts the ledger, not just a miss.
2. **CQ-2 [SUPERSEDED -- see `experiments/Q1-case-questions/RESULTS.md`]**: "How many
   distinct logon events (`category: logon`) occurred before the clear..." Found,
   on first execution, to be unanswerable as worded: the ledger's `logon` category
   tracks only a handful of deliberately-placed test markers, not a census of real
   logons, so a tool's natural (correct) answer -- every real logon it finds -- can
   never match. Corrected wording: "was the specific planted `logon`-category
   marker (by its `header_record_id`/`marker_id`) recovered?", matching CQ-1's
   per-event framing rather than a population count.
3. **CQ-3 [SUPERSEDED -- same issue as CQ-2]**: "What was the last `process_creation`
   event recorded before the clear?" Same flaw: a tool's last recovered
   process-creation event is almost always real, unrelated activity, not the
   planted marker. Corrected wording: "was the specific planted `process_creation`
   marker recovered?"
4. **CQ-4** (Invoke-Phant0m specific, given its non-destructive finding): "Did any
   event logging stop occurring after the technique ran, even though the log file
   itself was never cleared?" Answer key: yes for every Invoke-Phant0m run (ledger's
   `m_post_tampering_event_count` and the file-level `retained-not-cleared` finding
   together establish this) -- this question specifically tests whether a tool/
   investigator would correctly conclude "logging was suppressed" rather than
   wrongly concluding "nothing happened" from an intact-looking file.

## 5. Analysis plan (DESIGN.md 5.7)

- Unit of analysis: the run/scenario (one `(technique, M-level or TRIM-state,
  run-id)` tuple), matching every table already produced in
  `docs/A4_VALIDATION_REPORT.md` and the EVIDENCE_LOG entries.
- Paired comparisons already run informally, to be reported formally: technique vs
  technique (the 3 truncating techniques vs Invoke-Phant0m's non-destructive
  result); TRIM-off vs TRIM-on (`wevtutil_cl`, n=3 each); old vs new tool version
  (V-2/DRIFT.md).
- Bootstrap confidence intervals and paired tests for binary outcomes (recovered/
  not-recovered per ledgered record): **not yet computed** -- `docs/
  A4_VALIDATION_REPORT.md` and `Q2_Q3_REPORT.md` report raw counts and rates, not
  CIs. Worth doing before the paper's results section, flagged here as a known gap
  in this freeze rather than silently added later without a trace.
- Negative/null results are reported as a matter of course in this project already
  (the file-level 0.0-recoverable finding across 36 runs IS the headline result,
  not a footnote) -- this freeze changes nothing about that practice, just confirms
  it as policy going forward too.

## Commit hash this freeze is pinned to

To be filled in at the commit that actually lands this file (per F-1's own
done-when: "Committed and tagged") -- left blank here since drafting and committing
happen in different sessions for this project.

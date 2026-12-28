# Q-1: Case-question evaluation results

Evaluates `experiments/FROZEN.md`'s 4 case questions (CQ-1 through CQ-4) against
`evtx_dump` and Velociraptor's canonical records across the complete 48-run
file-level dataset (M0-M3, 4 techniques, 3 reps each). This is this project's one
genuinely prospective piece of work under F-1's freeze -- the questions were
defined before being run against anything.

## CQ-1: clean, meaningful result

"Did the marker event with the highest `header_record_id` occur before the clear?"
(ground truth: always yes, by ledger construction). Operationalized as: did the tool
recover that specific record at all? Result, both tools identical:

- **12/48 runs**: top marker recovered (all 12 are Invoke-Phant0m -- the technique
  that never clears anything).
- **36/48 runs**: top marker could not be attested (missed) -- all 3 truncating
  techniques, every M-level, every rep, no exception.

This matches `docs/A4_VALIDATION_REPORT.md`'s headline finding exactly, now
confirmed a fourth way (file-level schema classification, the literal Q-2 checker,
and now a case-question framing, on top of `scripts/checker.py`'s own original
finding).

## CQ-2 and CQ-3: a design flaw, caught on first execution, not a tool result

**Both of these case questions, as written in `FROZEN.md`, cannot be meaningfully
evaluated against real tool output, and this is not a tool-accuracy finding --
it's a flaw in how the questions themselves were specified.** Running them
literally produces 0/48 "correct" for every tool on both questions, which would be
a badly misleading thing to report at face value.

**Why**: CQ-2 asks "how many distinct logon events occurred before the clear, per
the ledger's own de-duplicated `header_record_id` set." The ledger's `category:
logon` field tracks only the handful of *deliberately placed test markers*
`Generate-Ledger.ps1` generates (often just 1, after de-duplicating the known
logon-marker bug, `docs/LEDGER_INTEGRITY_FINDINGS.md`) -- it is not, and was never
meant to be, a census of every real logon on the system. A recovery tool naturally
reports every logon event (`event_id == 4624`) it finds, planted marker or not --
real pre-clear system activity routinely includes dozens to hundreds of genuine
logons unrelated to the test marker. Comparing "ledger's marker-logon count" against
"tool's total-logon count" compares two different populations; they were never
going to match, independent of how good or bad any tool is. The same flaw applies
to CQ-3 ("last process_creation event") for the same reason -- the ledger's answer
is about one specific planted marker, the tool's natural answer is "the last
process-creation event of any kind it found," which is almost always a different,
unrelated, perfectly legitimate recovery.

**Concretely confirmed, not just reasoned about**: for one checked
`invoke-phant0m-M1-run-001` case, the ledger's `logon` marker set has exactly 1
entry; `evtx_dump`'s own recovered pre-clear data has 261 real logon events in the
same window. Both numbers are correct and real -- they just answer different
questions.

**Corrected formulation, for whoever picks this up next** (not applied
retroactively to this result -- that would be moving the target after seeing the
data, which this project's own conventions treat as something to flag, not do
silently): CQ-2 and CQ-3 should ask about the SPECIFIC planted marker event(s) by
their exact `header_record_id` or `marker_id`, the same way CQ-1 already does --
e.g. "was marker `<marker_id>` (a `logon`-category event) recovered?" -- not "how
many events of this category exist," which the ledger was never built to answer
completely. This is a one-line rewording, not a redesign, but it matters: it would
have changed what this evaluation actually tested.

## CQ-4 (Invoke-Phant0m-specific): answerable from data already in hand, not separately recomputed here

"Did logging stop occurring after the technique ran, despite the file never being
cleared?" `docs/A4_VALIDATION_REPORT.md`'s own aggregate numbers already support
"yes": Invoke-Phant0m's post-clear `live` record count is dramatically lower than a
comparable technique/M-level's (e.g. M2: Invoke-Phant0m `live=57` vs.
`mimikatz-clear`'s `live=7,494` in the same 15-minute-plus-activity-load window --
roughly 130x fewer new events, despite the file structurally remaining able to
accept them). Not re-run as a fresh pass here since the comparison is already fully
supported by committed data; flagged as "answerable, not separately computed" rather
than silently treated as done.

## Honest summary

- 1 of 4 case questions (CQ-1) executed cleanly and gives a meaningful, well-
  corroborated result.
- 2 of 4 (CQ-2, CQ-3) have a specification flaw found only by actually trying to run
  them -- corrected wording proposed, not retroactively applied.
- 1 of 4 (CQ-4) is answerable from existing data without a fresh run.
- This is itself a useful finding for Phase S's eventual methods section: even a
  freshly, carefully defined prospective evaluation surfaced a real design flaw on
  first contact with data -- worth keeping as an example of exactly the kind of
  thing pre-registration is supposed to catch, caught here slightly late (at
  execution rather than before it) but caught and corrected rather than silently
  worked around or reported misleadingly.

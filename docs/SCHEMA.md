# Canonical record schema (A-1)

Status: proposal, built while M3 ran on the VM (18-19 Dec 2026 session) -- not yet
reviewed or merged. Per `docs/DECISIONS.md`'s open question on whether A-1/A-2/A-3
should be built to the letter of `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md` or
whether `scripts/checker.py`'s ad hoc approach is accepted as satisfying them in
substance: this is the "build it to the letter" option, offered for comparison, not
a unilateral replacement of checker.py. Needs student/advisor sign-off before
anything here is treated as the project's actual schema.

Schema file: `data/schema/record.schema.json` (JSON Schema, draft 2020-12).

## Why this exists

`scripts/checker.py` (C5) already cross-references four tools' native outputs, but
it does so with per-tool parsing functions inlined in one script, and classifies
agreement (confirmed / single-source-unconfirmed / absent-but-byte-present) rather
than recovery provenance (live / recovered-from-slack / missed). A-1/A-2 ask for a
tool-agnostic record shape plus a recovery-status classification *per tool, against
the ledger* -- a different, complementary question from C5's "do the tools agree
with each other." Both can coexist: C5 answers "do N independent tools see the same
thing," this schema answers "what does tool X think this record's provenance is."

## ID spaces (read this before touching record IDs)

Confirmed empirically during the T-4/C5 work (see `checker.py` docstrings and
`docs/EVIDENCE_LOG.md` E-034/E-035), restated here because it is easy to get wrong:

- `evtx_dump`, Velociraptor's `carve_evtx`, and EvtxECmd's `EventRecordId` field all
  report the **same** semantic ID space -- confirmed by cross-checking a known
  record (first record after a clear: ID 1759 in all three).
- EvtxECmd also exposes `RecordNumber`, the raw on-disk chunk-local header field.
  This is **not** comparable across tools or across a clear event (it resets to 1
  after `wevtutil cl`, while `EventRecordId` does not). The EvtxECmd adapter uses
  `EventRecordId` only, never `RecordNumber`.
- libevtx's `evtxexport` CLI prints a field literally called "Event number," which
  is a **sequential export index** (1, 2, 3... in output order), not the record's
  actual ID. There is no flag that recovers the real ID from this tool's CLI output.
  The libevtx adapter therefore cannot do per-record classification and says so
  explicitly (see "Known gaps" below) rather than silently emitting wrong IDs.
- The ledger's `header_record_id` (`docs/LEDGER_SCHEMA.md`) is `Get-WinEvent`'s
  `RecordId`, captured before tampering. This matches the semantic ID space above,
  **only for the ledger's own before-tampering snapshot** -- it is the ground truth
  the other three tools' `event_record_id` values are checked against.

## Status classification rule

For each record a tool reports, given the run's ledger:

1. Compute `ledger_clear_boundary` = max `header_record_id` across the ledger's
   `pre_tampering_events` (null if the ledger has no clear technique, e.g. a Tier 1
   control run -- `ledger_clear_boundary_from_ledger()` in `src/adapters/base.py`).
2. `file_variant == "before"`, or boundary is null: `live`.
3. `file_variant == "after"` and `event_record_id <= boundary`: `recovered-from-slack`.
   (Not `recovered-from-unallocated` or `-vss` -- see the schema's own note: this
   project has not yet run an experiment that would distinguish those from slack.)
4. `file_variant == "after"` and `event_record_id > boundary`: `live` (ordinary
   post-clear activity).
5. Separately, for every ledgered `pre_tampering_events` entry whose
   `header_record_id` this tool's own reported ID set does NOT contain in the
   `after` file: emit a `missed` record. This is a per-tool statement ("tool X did
   not report this one"), not a claim that the data is gone -- whether it is
   genuinely gone or physically present-but-unrecovered is exactly what C5's
   byte-level cross-reference (E-034/E-035) already measures, and this schema does
   not re-decide that question.
6. If a before-file is available (`before_output_path`, used by the A-3 runner
   automatically): check whether the technique actually truncated anything
   (`base.technique_is_destructive` -- true unless the before-file's full record
   set is a subset of the after-file's, i.e. nothing was removed). If not
   destructive, every `recovered-from-slack` verdict from step 3 is relabeled
   `retained-not-cleared` instead. Found empirically, not designed up front: an M0
   Invoke-Phant0m run reported `recovered-from-slack` for all 1796 of its ledgered
   events (100% "recoverable") before this step existed, which turned out to mean
   Phant0m never truncated the file at all (see docs/A4_VALIDATION_REPORT.md) --
   there was nothing to recover. Without a before-file this step is skipped and the
   step-3 label stands as-is, which can overstate recoverability for a
   non-destructive technique.

## Known gaps (Rule 12 -- stated rather than hidden)

- **libevtx**: no per-record classification (see ID spaces above). The adapter
  returns an empty record list and a `note` field explaining why, matching
  `checker.py`'s existing `ids_from_libevtx_export()` behavior and comment.
- **recovered-from-unallocated / recovered-from-vss**: defined in the schema, never
  assigned. No adapter or data currently distinguishes these from
  `recovered-from-slack` -- that needs Phase C (disk/TRIM matrix) or a VSS-specific
  experiment, neither of which has been run.
- **EvtxECmd via the runner (A-3)**: EvtxECmd is Windows-only and was run directly
  on the lab VM, not invoked by `src/runner/`. The runner ingests its
  already-produced `*_Output.json` as a file input (`manifest` entries with no
  `command`), logging it as `invoked_externally` rather than `invoked` -- it does
  not pretend to have run the tool itself.
- **The ledger's `pre_tampering_events` can contain duplicate `header_record_id`s**:
  confirmed in all four committed M0 ledgers (`clear-eventlog`, `wevtutil-cl`,
  `mimikatz-clear`, `invoke-phant0m` -- run_adapters.py surfaces this via
  `ledger_warnings` in its run log), always exactly one duplicate, always two
  distinct `..._0001-logon` / `..._0002-logon` marker_ids resolving to the same
  real event, same timestamp, same message. Classification already handles this
  correctly (the ID set is de-duplicated before use), but this looks like a
  systemic timing issue in `Generate-Ledger.ps1`'s logon-marker generation (the two
  markers are requested too close together for a second, distinct logon event to
  occur in between) rather than a one-off. Worth checking whether M1/M2/M3 ledgers
  have the same pattern, and possibly fixing at the generator -- not done here,
  since it's outside this build's scope (schema/adapters/runner, not the PowerShell
  generator).
- **Unit tests use synthetic fixtures**, not real Tier 1 clean `.evtx` captures,
  because raw corpora are not committed to this repo (Rule 11) and generating a
  real Tier 1 control file requires the lab VM. The fixtures are small, hand-built
  excerpts in each tool's *real* output format (copied/trimmed from the actual
  `data/recovery-results/` files already in the repo), not invented formats. This
  should be swapped for a real VM-generated Tier 1 control run before A-2's own
  acceptance criterion ("passes unit tests on Tier 1 clean files") is considered
  fully met.

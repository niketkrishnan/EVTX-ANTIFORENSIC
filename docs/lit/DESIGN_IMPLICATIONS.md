# DESIGN_IMPLICATIONS.md (8 Dec 2026)

Everything here is either already implemented correctly (marked DONE) or a genuinely new consequence for not-yet-started work. Nothing requires reopening P0-1/P0-2/P0-3/P0-6/P0-7/T-1/T-2, which are already DONE per `docs/TASKLOG.md`.

| # | Implication | Status |
| --- | --- | --- |
| 1 | Security-channel markers must be real audited actions, not `eventcreate` | **DONE** — already how `Generate-Ledger.ps1`/`LEDGER_SCHEMA.md` work; D-009 formalises it |
| 2 | Key every ledger event by provider + event ID + version + record ID, never event ID alone | **Partially done** — `LEDGER_SCHEMA.md` already separates header-level and content-level fields (good); confirm `provider` and event `version` are captured per record, not just `event_id`, before Phase A/recovery-tool adapters are built (S-053) |
| 3 | Never use `wevtutil epl`/export output as the ground-truth source | For P0-5/Phase T technique scripts: confirm none of the planned techniques route through export before hashing/ledgering (S-001, S-055) |
| 4 | Do not trust file-header ChunkCount for a live-collected file; compute from file size instead | For T-3 (disk-image/file hashing, not yet started) — needs a lab test (CLAIMS_TO_VERIFY B4) before relying on chunk counts in the canonical schema |
| 5 | Pin and record exact tool versions/flags/commits for every recovery run; published claims about default behaviour already conflict between sources | Already required by execution-instructions Rule 4; this literature pass adds two concrete version-drift data points (S-022 vs S-023; S-054 vs S-023) worth citing as *motivation* for RQ5, not just methodology |
| 6 | NTFS transparent compression on `winevt\Logs` may defeat chunk-signature carving (LZNT1) | New candidate Phase C configuration factor, vendor claim only (S-050) — advisor to decide whether to add to the configuration matrix in Section 5 of DESIGN.md |
| 7 | Error taxonomy: classify every ledger-vs-tool discrepancy as INCOMP / MISINT / INAC (ASTM E3016-18 via S-038), on top of the existing fix/regression/unknown classification for version drift | For Phase Q/S metric design; complements, does not replace, DESIGN.md Section 5.5 |

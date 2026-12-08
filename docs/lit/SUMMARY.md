# SUMMARY.md (8 Dec 2026) — read this first in docs/lit/

This is the literature-track deliverable DESIGN.md Section 3 and the execution instructions' P0-1 task both call for (`docs/lit/`), built from a web-search-only pass. It supplements, and does not replace, the "Literature TODO" database search DESIGN.md Section 3 still requires with the supervisor.

**Update 8 Dec 2026 (LIT-2):** the Velociraptor PR #5063 merge status is now confirmed (merged, shipped in v0.77.4), and the Arctic Wolf vs Rust evtx conflict is substantially narrowed -- see the top of `CLAIMS_TO_VERIFY.md` and `NOVELTY_ASSESSMENT.md` point 1 and 3 for what changed.

## What changed since DESIGN.md was last written
1. Velociraptor's `carve_evtx` is now documented on the official VQL reference, with more detail than when DESIGN.md Section 3 was written (still don't know the merge/release version — Q3).
2. A new closest-related-work source was found: the **IoI Framework** (S-046), a ground-truthed anti-forensic case catalogue with one EVTX case. Affects how the paper's related-work section should word its novelty claim (see `NOVELTY_ASSESSMENT.md`).
3. Published sources now **conflict** on whether any tool flags recovered/pre-clear records: Arctic Wolf (S-022, "no tool flags it") vs the current Rust evtx README (S-023, documents a `recovered: true` flag) vs Forensics Wiki (S-054, says the opposite of S-023 for default behaviour). This is not resolvable by more reading — it needs the lab (`CLAIMS_TO_VERIFY.md` B1/B2), and it's the single most important open item.
4. Checker framing (RQ7, contribution 5) is reframed per D-008: cross-tool consistency/abstention, not "flagging exists" — no implementation change, wording only.

## What this pass did NOT do
No database search (IEEE/ACM/ScienceDirect/SpringerLink/Google Scholar/dblp/arXiv/Semantic Scholar/DFRWS), no snowballing, three themes untouched (tampering-detection literature, statistics sources, venue-fit papers). This is exactly what DESIGN.md Section 3's own "Literature TODO" already flags as still needed — unchanged status, not a new gap.

## Everything already correctly resolved elsewhere in this repo (do not redo)
Corpus licences and counts (`docs/CORPORA.md`), the Security-channel marker design (`docs/LEDGER_SCHEMA.md`), tool independence caution (DESIGN.md Section 5.3). See `CLAIMS_TO_VERIFY.md` Section A.

## Files in this folder
`LITERATURE_MATRIX.md` (52-row register with read-depth/status), `SEARCH_LOG.md` (queries run and NOT run), `NOVELTY_ASSESSMENT.md`, `CLAIMS_TO_VERIFY.md`, `OPEN_QUESTIONS.md`, `DESIGN_IMPLICATIONS.md`, `notes/S-nnn.md` (22 per-source detail notes).

# CLAIMS_TO_VERIFY.md (8 Dec 2026)

Consolidated findings from the web-only literature pass (6-8 Dec 2026), reconciled against this repo's current state as of commit `10b13b2`. Each row says whether it's already resolved by existing repo work, needs the lab, or needs a database/supervisor session. IDs are canonical per `docs/SOURCES.md`.

**Update 8 Dec 2026**: item B6 (Velociraptor PR #5063 merge status) is now RESOLVED -- see new row in Section A below. This also substantially re-scopes B1/B2 (the Arctic Wolf vs Rust evtx conflict), narrowing it to one specific, cheaper test rather than a three-way contradiction.

## A. Already resolved by existing repo work — no action needed, just cross-reference
| Finding | Resolved by |
| --- | --- |
| **Velociraptor PR #5063 merged and shipped (was B6)** | Merged 2026-10-07 by scudette, commit `fa9a5b4cd1a26f4a630f1ccdcb12713efc195af7`; first shipped in release **v0.77.4** (2026-11-23) as artifact `Windows.Carving.Evtx`. PR author states explicit known limitation: "Old records in chunk slack are not recovered yet." This independently corroborates Arctic Wolf's (S-022) finding for a second, unrelated tool -- see `docs/SOURCES.md` S-024. |
| EVTX-ATTACK-SAMPLES file count (200 vs 278) and licence | `docs/CORPORA.md` — 278 files, commit `4ceed2f4706daf601c212a8f91c113dd85349a2c`, GPL-3.0 per `LICENSE.GPL` at that commit. Already done to a higher standard (V7: licence at a commit) than my web search could verify. |
| evtx-baseline licence | `docs/CORPORA.md` — Apache-2.0, release v0.8.5. Already done. |
| Security-channel ground-truth marker | `docs/LEDGER_SCHEMA.md` / `Generate-Ledger.ps1` already use real audited actions (account_management, logon, service_install, scheduled_task categories), not `eventcreate`, for exactly the reason S-056 documents (eventcreate cannot write to Security). D-009 (see DECISIONS append) formally records this; no implementation change needed. |
| "evtx and libevtx are independent" caution | DESIGN.md Section 5.3 already states the independence rule (check source/dependencies, Plaso wraps libevtx). Consistent with S-054's parser-differences notes. |

## B. Needs the Windows lab VM (P0-4, P0-5, and later Phase V/T work)
| # | Claim | Source | Why it needs the lab |
| --- | --- | --- | --- |
| 1 | **[RE-SCOPED 8 Dec 2026, narrower]** Rust evtx's `"recovered": true` marker vs Arctic Wolf's "no tool flags it" claim | S-022 vs S-023 | **No longer a 3-way contradiction.** Velociraptor's own carve_evtx PR author independently confirms the same "chunk slack not recovered" gap Arctic Wolf reports, for a completely different tool -- so S-022 is corroborated, not contradicted, by S-024. The only remaining open question is whether Rust evtx (S-023) is the *one* exception, i.e. whether its `--recover-records` flag genuinely surfaces in-file chunk-slack records that `wevtutil cl` left behind. Run `evtx_dump --carve --recover-records -v` (pinned version per `docs/TOOLS.md`: 0.16.1 CLI / 0.17.0 wheel) against a file actually tampered with `wevtutil cl`, and check whether any `"recovered": true` record has an EventRecordID that predates the clear event (1102). Corpus EVTX files are gitignored (see `.gitignore`), so this cannot be tested from the Claude sandbox -- needs the lab VM or any machine with a real cleared .evtx. This single test now resolves a narrower, cheaper question than originally scoped, and directly feeds RQ4/RQ7. |
| 2 | Whether Forensics Wiki's "Rust skips rest of chunk after invalid record" (S-054) describes the *current* evtx version's default (no-flags) behaviour, vs S-023's flagged behaviour | S-054 vs S-023 | Same test as #1 above, run once with no flags and once with `--carve --recover-records`; likely these describe two different modes of the same tool (default vs explicit recovery flags) rather than a real contradiction -- confirm with the actual output. |
| 3 | `--validate-checksums` semantics on the pinned evtx version | S-023 (README doesn't mention it) | Run `evtx_dump --help` on whichever version is pinned and record the output in `docs/TOOLS.md`. |
| 4 | Habr's claim that live-collected files have an unreliable header ChunkCount | S-050 | Collect an EVTX file while it's still open/live on the VM and check `info -i` (or equivalent) chunk count vs (file_size - 4096)/65536. Relevant to T-3 (not yet started) disk-image hashing design. |
| 5 | Phant0m vs `Write-EventLog`: does a log entry made via the .NET API appear after the service threads are killed? | S-058 (single unverified blog claim) | Relevant only if/when Invoke-Phant0m is run (P0-5); test once that technique is reached. |
| 6 | Velociraptor `carve_evtx` PR #5063 merge status and first-shipped release | S-024 | Already a known P0-4/TOOLS.md blocker (GitHub API rate-limited); re-try with an authenticated request or the `gh` CLI from WSL rather than the sandbox's unauthenticated rate limit. |
| 7 | Mimikatz: confirm the actual installed build matches the D-007 hash, or that no newer official tag exists | S-057 | Part of P0-5. |

> **LIT-3 progress (9 Dec 2026):** Section C items touching S-007 body and S-041 are closed (see notes S-007, S-041); NIST IR 8354 partly read (S-065); the DFRWS APAC full text, S-039 full text, the 17-seed database sweep, snowballing and Themes G, I, J remain open and need institutional access (SEARCH_LOG.md Part B status).

## C. Needs a real database session (supervisor), per DESIGN.md Section 3's own "Literature TODO" — unchanged by this pass
Run the listed seed queries on IEEE Xplore, ACM DL, ScienceDirect/FSI:DI, SpringerLink, Google Scholar, arXiv, dblp, Semantic Scholar, DFRWS archive (none were queried directly in this or the earlier pass — see `SEARCH_LOG.md` Part B for the exact list and what was/wasn't covered incidentally by general web search). Specifically:
- Snowball backward/forward from S-022 (Arctic Wolf), S-025 (Shin 2016), S-026 (ICDF2C 2017), and S-027 (Velociraptor methodology preprint — see below).
- Themes not touched at all: tampering/timestamp-manipulation detection literature, statistical-methods sources for Phase S, and venue fit (recent DFRWS/WIFS/TrustCom papers) — DESIGN.md Section 9 names WIFS, TrustCom, DFRWS as candidates but their recent proceedings were not searched.
- Read in full: Schuster 2007 body (S-007, abstract-only so far), S-039 and S-041 full texts (both paywalled/snippet so far), the **DFRWS APAC 2026 version of S-027** (a different-authored-but-related entry was found with different case studies than the arXiv preprint — read it before finalising the Section 3 novelty claim, since it may contain measurements the preprint lacks).
- Resolve: Park 2013 bibliographic details (cited by S-025 but not independently found), EVTXtract provenance, NIST IR 8354.

## D. New sources found this pass not yet in `docs/SOURCES.md` main table (see Leads at the bottom of that file)
Park 2013, EVTXtract, Talebi 2015, Do 2014, Ibrahim 2012, NIST IR 8354, Lyle & Ayers 2014, MS-EVEN6 spec, libevtx format asciidoc, four more SSD/TRIM papers cited by S-043.

## F. Added 12 Dec 2026 (advisor sweep; read with SEARCH_LOG rows 81-96)
| # | Claim | Source | What would settle it |
| --- | --- | --- | --- |
| F1 | **EvtxECmd 2026.11.0 adds `--rr`**, recovering records from chunk slack and cleared chunks (Recovered = Slack / ClearedChunk / AfterError). The lab VM already runs 2026.11.0 (TOOLS.md, E-025), but no run has used `--rr`: E-025 and the T-4 checks used `--json` only. | S-078 (changelog, README, PR #268, commits) | On the lab VM: confirm `EvtxECmd --help` lists `--rr`, then run with and without `--rr` on the stored exports in `data/results/` and on raw copies. If real, Arctic Wolf's "no tool flags these records" (S-022) is outdated for this tool, and this must be a recorded tool-version row in the paper. |
| F2 | **Capture method may invalidate E-026.** All before/after captures go through `wevtutil epl` (`Techniques-Common.ps1`), which re-serialises the log into a new file. The repo's own S-001 says never to use exported files as ground truth. E-026's 0/93 and the other tools' "nothing recovered" were measured on such an export. The code header itself says the capture path is UNTESTED on real Windows. | `src/techniques/Techniques-Common.ps1` (line ~55); S-001; E-026 | Take a byte-level copy of the same log before and after one run (VSS copy, or a powered-off disk read from the host), run the same three tools plus EvtxECmd `--rr`, and compare against the export. Until then E-026 should be labelled "on a wevtutil export", not "on the log". |
| F3 | libevtx reporting 93 recovered candidates in a *re-serialised export* (E-026) is unexplained. An export writes new chunks, so where the 93 came from, and whether a raw copy shows more, fewer or different ones, is not known. | E-026 | Same test as F2. |
| F4 | Hayabusa `-x` only recovers empty-page chunks, not chunk slack (issue #101). | S-079 | Crafted-chunk report with no maintainer response. Reproduce on a real cleared log before citing. Default: do not cite. |
| F5 | Rust `evtx_dump --recover-records` renders some records with the wrong template (the PR text says 1,776 records were recovered by both tools and 112 further Rust records use the wrong template; the PR snippet I saw is cut off, so the exact denominator is not confirmed), per the EvtxECmd PR text. | S-078 | Vendor-reported on its own corpus. Reproduce by diffing both tools on the same files. Relevant to RQ on tool agreement. |

## E. Decisions already settled since the earlier draft of this file (do not re-raise)
Mimikatz policy (D-007), C5/checker framing (D-008), Security-channel marker (D-009, already matched existing implementation) — see `docs/DECISIONS.md`.

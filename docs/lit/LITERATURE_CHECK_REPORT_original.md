> **Original first-pass report, 6 Dec 2026, committed to the repo 8 Dec 2026 (kept verbatim as historical record; was never in git before, only a chat upload).** Superseded for current status by `docs/lit/SUMMARY.md`, `docs/lit/CLAIMS_TO_VERIFY.md` and `docs/lit/LITERATURE_MATRIX.md` -- those three reflect everything in this report plus the LIT-1/LIT-2 corrections (see `docs/TASKLOG.md`). Keep this file for traceability of what the project's S-id numbering originally looked like before the 8 Dec 2026 renumbering recorded in `docs/SOURCES.md`.

# Literature check report: "Erased but not gone" (EVTX anti-forensic recoverability) and the earlier EVTX parser-divergence framing

Date of check: 6 Dec 2026. Method: general web search and page fetches only (see Section 8 for what this cannot cover). Status labels follow `01_LITERATURE_AND_VERIFICATION_INSTRUCTIONS.md`: VERIFIED (page opened and read), SNIPPET (seen in search results only), UNVERIFIED (not checked).

## 1. Bottom line

- **Not claimable:** "event logs can be carved or recovered after clearing" (documented since 2007 and in tools), and "tools disagree on damaged files" (documented in changelogs and issue trackers).
- **Appears open (provisional, search-only):** a systematic, ground-truthed measurement of how much evidence survives *real attacker log-tampering techniques*, across techniques, Windows builds, disk configurations and tool versions. The closest items are qualitative (two incident case studies; one single-scenario lab case; blog posts).
- **Biggest risk is timing, not absence.** The area moved fast in the last two months: an incident-response firm published the "cleared logs keep old records" finding on 19 Nov 2026 and recommended that tools flag such records; a Rust parser changed its default damaged-record behaviour on 30 Oct 2026; a Velociraptor carving plugin was proposed in Oct 2026; EvtxECmd gained hidden-record flagging in 2026.10.0. A vendor could ship the "flag pre-clear records" feature before we finish.
- **No single work found covers three or more of the proposed contributions**, so the escalation rule in file 01 is not triggered. Two items need a full read first (Section 5).

## 2. What is known (verified or seen)

| Finding | Source | Status |
| --- | --- | --- |
| Clearing a log truncates after the first 64 KB cluster and resets record numbers; the rest of that first cluster still holds old records (two incident cases: 104 records recoverable in one; 43 of 44 records unallocated in another). Authors report no forensic tool they tested flags such slack records; one tool parses sequentially without the header and may surface them but does not mark which predate the clear | S-022 Arctic Wolf, 19 Nov 2026 | VERIFIED (full page read) |
| Rust `evtx`: clearing leaves old records in cleared chunks and in chunk slack; `--recover-records` marks them `recovered`; `--carve` carves chunks from disk images, unallocated space, memory dumps | S-023 repository README | SNIPPET (README text in search result) |
| Rust `evtx` PR #330 (merged 30 Oct 2026): a corrupt record header used to end the chunk, losing later live records; after the fix 40 + 21 + 114 = 175 more records appear in default mode on three samples; libevtx (20260705) also stops at the bad record. Sample counts change, for example 335 to 449 records on the zero-data-size sample | S-003 | VERIFIED (full page read) |
| EvtxECmd / evtx library 2026.10.0: new parser; record counts match Rust `evtx` over 1,039 logs, about 331,000 more records than before (1,283,606 to 1,614,510); damaged chunks or records are logged and skipped; records hidden in another record's slack (DanderSpritz eventlogedit) are returned with a HiddenRecord flag | S-002 | VERIFIED for the quoted numbers (release text in search result); re-open the release page before citing |
| Velociraptor `carve_evtx` plugin proposed (PR opened Oct 2026): scans raw disk, unallocated space, pagefile, memory; flags damaged chunks; stated limitation: old records in chunk slack not recovered yet | S-024 | SNIPPET; merge status unknown |
| Academic EVTX recovery work exists: Shin, Cheon, Kim, J. KIISC 26(2):387-396 (2016), recovery algorithms for deleted or damaged EVTX, success rates from experiments; a DFRWS APAC 2023 paper summarises that chunk-unit recovery is more efficient without intentional damage and record-unit recovery otherwise. "A Novel File Carving Algorithm for EVTX Logs" (ICDF2C 2017, Springer) | S-025, S-026 | SNIPPET (abstracts); authors of S-026 UNVERIFIED |
| Format and carving background: Schuster, DFRWS 2007 (Vista event log format; carving from raw images) | S-007 | SNIPPET |
| One lab case (Velociraptor methodology paper) where event logs are cleared and Prefetch/USN artifacts still support detection | S-027 arXiv 2606.28812 | SNIPPET |
| AI method for attack-trace reconstruction under anti-forensics (wiped logs) | S-028 arXiv 2605.29269 | SNIPPET; not read |
| Supply-chain attack observability: 37 of 47 attack steps produced an indicator | S-029 arXiv 2603.16694 | SNIPPET |
| Practitioner write-ups on what each clearing method leaves (wevtutil, Clear-EventLog, Phant0m, record-ID gaps, carving from slack, unallocated space, pagefile, VSS) | S-030 to S-037 | SNIPPET, grey literature |
| SSD/TRIM and garbage collection strongly affect deleted-data recoverability, and time since deletion and disk usage matter | S-043, S-044 and others | SNIPPET |
| Forensic tool validation frameworks (NIST CFTT, accuracy/repeatability/reproducibility, ground-truth comparison, per-function error rates) | S-038 to S-041 | SNIPPET |

## 3. Novelty assessment (proposed contributions for the reworked project)

| ID | Contribution | Closest prior work | Verdict (provisional) |
| --- | --- | --- | --- |
| N1 | Ground-truthed measurement of evidence surviving real anti-forensic techniques (clear via wevtutil, PowerShell/API, GUI, service stop plus file delete, event-log thread suspension) across Windows builds | S-022 (two incidents, qualitative), S-027 (one scenario), blogs | OPEN, high scoop risk |
| N2 | Cross-tool and cross-version comparison of recovery (carving, slack, recover-records) on the same tampered files | S-003, S-002 changelogs; S-022 notes tools do not flag slack records | OPEN |
| N3 | Quantitative model of the recoverable fraction (for example vs events written since the clear, log volume, first-chunk residue) | S-022 describes the mechanism only | OPEN |
| N4 | Sensitivity to real configuration: TRIM on/off, virtual vs physical disk, Volume Shadow Copy, collection method (live vs offline) | Generic SSD/TRIM literature (S-043, S-044), not EVTX | OPEN |
| N5 | Checker that marks records predating a clear and abstains on disagreement | S-022 recommends the feature; EvtxECmd HiddenRecord covers a different slack case | PARTLY COVERED by recommendation; implementation unreported |
| N6 | Header vs content semantics and version drift of parsers (from the earlier framing) | S-001 (2019), S-002, S-003 | Version drift OPEN; header-timestamp issue COVERED (do not claim) |

What cannot be claimed: first EVTX carving method; first observation that cleared logs retain records; first tool disagreement report; header-timestamp skew on export.

## 4. Design implications from the literature

1. **TRIM and disk type are a major validity threat.** Lab VMs can overstate recoverability versus physical SSDs with TRIM. The design must vary and report TRIM state, disk type and time-to-acquisition, and include at least one physical-SSD run if hardware is available.
2. **First-chunk residue is the mechanism to model.** Recoverable fraction should depend on how many events were written after the clear; this is directly testable with the ledger.
3. **Treat tool versions as an axis.** Behaviour changed in Oct 2026 in two tools; record exact versions and hashes every run.
4. **Tool coverage is a moving target.** Re-check EvtxECmd, Velociraptor and the Rust crate monthly; log new features in `DECISIONS.md`.
5. **Ethics and tooling.** Use only openly available techniques in an isolated VM; skip leaked-exploit tooling (eventlogedit-style deletion appears only as a possible detection target, not a tool we run).
6. **The AI angle is crowded and fast-moving (S-028).** Keep it out unless a specific need appears.

## 5. Must read in full before any citation (not done in this pass)

S-025 (Shin 2016, Korean), S-026 (ICDF2C 2017; confirm authors), S-027 (Velociraptor methodology paper, FSI:DI reference), S-028 (HunterAgent), S-029, S-007, S-008, S-009 (note: see correction below), S-038 to S-041, and the Velociraptor PR status.

## 6. Corrections to earlier records

- **S-009** in `docs/SOURCES.md` is "Automated Windows event log forensics", DFRWS 2007, by **Rich Murphey**, not Schuster. It concerns repairing carved **NT5 (.evt)** logs, not EVTX. Schuster wrote S-007.
- **S-002** URL `https://github.com/EricZimmerman/evtx/releases/tag/2026.10.0` is now confirmed as a real page returned by search. Its text says the "1,039 test logs" comparison was against the Rust evtx parser.
- **Habr** (S-005) shows the DIRTY/FULL/NO_CRC32 flag semantics and notes EventRecordID gaps can indicate deleted events; the understated `chunk_count` claim was **not** re-verified in this pass.
- The master document's statements that the NCC finding and EvtxECmd numbers are verified stand; the Forensics Wiki, Chainsaw/Hayabusa/Plaso independence, corpus licences, and Microsoft `wevtutil`/`eventcreate` documentation remain **UNVERIFIED**.

## 7. Claims-to-verify status (file 01, Section 9)

| # | Item | Status after this pass |
| --- | --- | --- |
| 1 | NCC Group 2019 details | VERIFIED (earlier full read) |
| 2 | EvtxECmd 2026.10.0 numbers | VERIFIED (release text); re-open page |
| 3 | Rust evtx PR #330, 175 records | VERIFIED (full read) |
| 4 | Forensics Wiki statements | UNVERIFIED this pass |
| 5 | Habr claims (understated chunk_count, python-evtx carving, golang panic) | PARTIAL; chunk_count claim needs reproduction |
| 6 | `--carve`, `--recover-records` semantics | VERIFIED from README text; `--validate-checksums` still needs checking on the version used |
| 7 | Chainsaw/Hayabusa on Rust crate; Plaso wraps libevtx | UNVERIFIED |
| 8-10 | Corpus licences and counts (EVTX-ATTACK-SAMPLES, evtx-baseline, Hayabusa samples) | UNVERIFIED |
| 11 | Microsoft docs for `wevtutil epl`, `eventcreate` | UNVERIFIED |
| 12 | libevtx format documentation fields | UNVERIFIED (cited by S-022) |
| 13 | Decision-record sources S-017 to S-021 | UNVERIFIED; new crowdedness evidence added below |

## 8. Limits of this check

- Search used a general web search tool. IEEE Xplore, ACM Digital Library, ScienceDirect, SpringerLink and dblp were **not queried directly**; paywalled and Korean-language papers were seen only as abstracts or citations. "Not found" statements therefore mean "not found by these searches", not "does not exist".
- Only three sources were read in full (S-001 earlier, S-003, S-022). Everything else is snippet-level.
- The supervisor or a student with database access should run the Section 9 queries on the five databases and snowball citations from S-022, S-025, S-026, S-027.

## 9. Search log (new in this pass, 6 Dec 2026)

| # | Query (abridged) | Source type | Outcome |
| --- | --- | --- | --- |
| 1 | empirical security analysis of real-world MCP servers, large-scale study 2026 | web | Crowded: multiple large studies (decision record) |
| 2 | digital forensics artifacts Windows Recall / Copilot / ChatGPT desktop app | web | Crowded (decision record) |
| 3 | constant-time violations compiler optimisation PQC ML-KEM timing leakage study | web | Crowded (decision record) |
| 4 | vulnerability scanner comparison ground truth Vulhub CVE containers Nuclei OpenVAS | web | Crowded (USENIX Security 2025 paper) |
| 5 | Sigma rules conversion backends differential testing | web | Practitioner discussion only |
| 6 | Windows event log clearing anti-forensics recovery carving Phant0m wevtutil cl | web | Practitioner material; no systematic study found |
| 7 | forensic artifacts left by C2 frameworks; Atomic Red Team coverage | web | Related: S-028, S-029 |
| 8 | recovery of deleted Windows event log records after clearing, unallocated space, EVTX carving experiment | web | S-023, S-024, S-030 to S-033 |
| 9 | Arctic Wolf Windows event log cleared EVTX slack space | web + fetch | S-022 (VERIFIED) |
| 10 | Digital Investigation / DFRWS Windows event logs anti-forensic log deletion detection recovery | web | S-007, S-009, S-025, S-026 |
| 11 | "Study on recovery techniques for the deleted or damaged event log" Shin 2016 | web | S-025, S-026 details |
| 12 | SSD TRIM NTFS deleted file recovery carving success over time | web | S-043, S-044 |
| 13 | digital forensic tool validation methodology NIST CFTT reproducibility version differences | web | S-038 to S-041 |
| 14 | EvtxECmd 2026.10.0 release notes | web | S-002 confirmed |
| Fetch | PR #330 (full); Arctic Wolf blog (full) | fetch | S-003, S-022 VERIFIED |

Earlier-session searches (EVTX parser comparison, AutoDFBench, EvtxECmd vs Rust, anti-forensics academic, EVTX corpora and licences, dirty flag and checksum options) remain valid; their queries are in the conversation history and should be copied into `docs/lit/SEARCH_LOG.md`.

## 10. New register entries (continue from S-021)

| ID | Source | URL | Read depth |
| --- | --- | --- | --- |
| S-022 | Arctic Wolf (Pixley, Draeger), "Windows Event Log Cleared? Think Outside the Box", 19 Nov 2026 | https://arcticwolf.com/resources/blog/windows-event-log-cleared-think-outside-the-box/ | full |
| S-023 | omerbenamram/evtx README (carve, recover-records) | https://github.com/omerbenamram/EVTX | snippet |
| S-024 | Velociraptor PR #5063, carve_evtx | https://github.com/Velocidex/velociraptor/pull/5063 | snippet |
| S-025 | Shin, Cheon, Kim, "Study on Recovery Techniques for the Deleted or Damaged Event Log(EVTX) Files", J. KIISC 26(2), 2016 | https://koreascience.kr/article/JAKO201615139871231.pdf | snippet |
| S-026 | "A Novel File Carving Algorithm for EVTX Logs", ICDF2C 2017 | https://link.springer.com/10.1007/978-3-319-73697-6_7 | snippet |
| S-027 | Velociraptor unified detection-forensics methodology | https://arxiv.org/pdf/2606.28812 | snippet |
| S-028 | HunterAgent, trace reconstruction under anti-forensics | https://arxiv.org/pdf/2605.29269 | snippet |
| S-029 | Observability limits in software supply chain attacks | https://arxiv.org/pdf/2603.16694 | snippet |
| S-030 | evtxparser.com, "Tampered event logs and what survives" | https://www.evtxparser.com/en/blog/evtx-tampering-what-survives | snippet |
| S-031 | evtxparser.com, "Event log clearing and the gaps that survive" | https://www.evtxparser.com/en/blog/event-log-clearing-evidence | snippet |
| S-032 | Forenza, EVTX subsystem overview | https://forenza.io/windows-eventlog-channel-evtx-overview/ | snippet |
| S-033 | Windows Incident Response blog, "Event Logs" (2016) | http://windowsir.blogspot.com/2016/03/event-logs.html | snippet |
| S-034 | MITRE ATT&CK T1070.001 | https://attack.mitre.org/techniques/T1070/001 | snippet |
| S-035 | Sophos community, removal of .evtx files | https://community.sophos.com/intercept-x-endpoint/i/att-ck/t1070-001---indicator-removal-on-host-clear-windows-event-logs---removal-of-evtx-files | snippet |
| S-036 | "Windows Event Log Manipulation: From wevtutil to Invoke-Phant0m" (Medium) | https://oykuzeynepk.medium.com/windows-event-log-manipulation-from-wevtutil-to-invoke-phant0m-and-what-each-one-leaves-behind-c7011b5b7b6e | snippet |
| S-037 | svch0st, "Event Log Tampering Part 1: Disrupting the EventLog Service" | https://svch0st.medium.com/event-log-tampering-part-1-disrupting-the-eventlog-service-8d4b7d67335c | snippet |
| S-038 | NIST, "An Abstract Model for Digital Forensic Analysis Tools" | https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=956646 | snippet |
| S-039 | "Towards Reliable Digital Forensics Investigations through Measurement Science", WIREs Forensic Science | https://wires.onlinelibrary.wiley.com/doi/am-pdf/10.1002/wfs2.1367 | snippet |
| S-040 | "Measuring Accuracy of Automated Parsing and Categorization Tools in Digital Investigations" | https://arxiv.org/pdf/1502.05186 | snippet |
| S-041 | NIST, "Ten years of computer forensic tool testing" | https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=909329 | snippet |
| S-043 | Hadi et al., SSD forensics and TRIM, arXiv 2307.10192 | https://arxiv.org/abs/2307.10192v1 | snippet |
| S-044 | AUT thesis, impact of TRIM and GC on recoverability over time and disk usage | https://openrepository.aut.ac.nz/items/79b0e69a-c1dd-449a-91d3-80b3252a2f62 | snippet |
| S-045 | Joun et al., data remnants of Microsoft 365 documents, FSI:DI 46 (2023) 301612 | https://www.dfrws.org/wp-content/uploads/2024/04/Data-remnants-analysis-of-document-files-in_2023_Forensic-Science-Internatio.pdf | snippet |

(Decision-record items: MCP studies arXiv 2607.11086 and 2506.13538; ChatGPT Windows app forensics arXiv 2505.23938; USENIX Security 2025 "Trust but Verify"; PQC eprint 2026/2744 and 2026/2653. All snippet-level.)

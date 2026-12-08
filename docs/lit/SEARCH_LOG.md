# SEARCH_LOG.md

Date of all entries: 6 Dec 2026 (one working session). Tool: the Claude web_search and web_fetch tools only (general web index, "standard" mode unless marked "extended"). **No bibliographic database (IEEE Xplore, ACM DL, ScienceDirect, SpringerLink, Google Scholar, dblp, Semantic Scholar, DFRWS archive search) was queried by me.** Result counts are NOT recorded as exact numbers because the tool returns a ranked top set (about 10 per query) and I did not count; "selected" says what I opened or used. Everything in Part B must still be run by a person or account with database access.

## Part A. Queries actually run (web, 6 Dec 2026)

| # | Query (exact) | Mode | Used for | Selected / outcome |
| --- | --- | --- | --- | --- |
| 1 | EricZimmerman evtx releases 2026.10.0 | standard | S-002 | NuGet package listing (2026.10.0, 16 Oct 2026) |
| 2 | EvtxECmd 2026.10.0 release notes new parser HiddenRecord 1,614,510 records | standard | S-002 | NuGet README (HiddenRecord) |
| 3 | EricZimmerman evtx release 2026.10.0 "1,039" test logs Rust evtx parser HiddenRecord | extended | S-002 | GitHub release page + changelog opened |
| 4 | Velocidex velociraptor pull 5063 carve_evtx | standard | S-024 | docs.velociraptor.app carve_evtx page |
| 5 | github.com Velocidex velociraptor pull 5063 carve_evtx plugin merged | standard | S-024 | PR page NOT returned (forks only) |
| 6 | sbousseaden EVTX-ATTACK-SAMPLES LICENSE GPL-3.0 | standard | F | mirror listings only (GPL-3.0, "200 EVTX examples") |
| 7 | NextronSystems evtx-baseline repository license | standard | F | mirror listing only (Apache-2.0) |
| 8 | Yamato-Security hayabusa-sample-evtx repository license evtx files count | standard | F | NOT FOUND (licence, count) |
| 9 | Study on Recovery Techniques for the Deleted or Damaged Event Log (EVTX) Files Shin Cheon Kim | standard | S-025 | abstract found |
| 10 | koreascience (Korean title string for the Shin paper) | standard | S-025 | PDF URL found, then fetched in full |
| 11 | "A Novel File Carving Algorithm for EVTX Logs" authors ICDF2C 2017 Springer LNICST 216 | standard | S-026 | author list, EUDL record |
| 12 | eudl.eu "A Novel File Carving Algorithm for EVTX Logs" experiment EnCase results recovered logs | standard | S-026 | EUDL PDF fetched in full |
| 13 | Velociraptor unified detection forensics methodology arXiv 2606.28812 | standard | S-027 | arXiv PDF fetched in full |
| 14 | Velociraptor detection forensics methodology event log clearing Prefetch USN arXiv 2606.28812 authors | standard | S-027 | title/authors; found DFRWS APAC 2026 entry |
| 15 | HunterAgent attack trace reconstruction anti-forensics arXiv 2605.29269 | standard | S-028 | PDF fetched |
| 16 | Observability limits software supply chain attacks arXiv 2603.16694 37 of 47 attack steps indicator | standard | S-029 | v1 HTML fetched |
| 17 | "Observability Limits in Advanced Software Supply Chain Attacks" empirical study attack steps indicator | standard | S-029 | final-version title, CCS '26 acceptance |
| 18 | Hadi SSD forensics TRIM garbage collection arXiv 2307.10192 | standard | S-043 | full PDF fetched; abstract page re-fetched for authors |
| 19 | AUT thesis impact of TRIM and garbage collection on recoverability... openrepository.aut.ac.nz | standard | S-044 | abstract/metadata |
| 20 | Measuring Accuracy of Automated Parsing and Categorization Tools in Digital Investigations arXiv 1502.05186 | standard | S-040 | abstract/intro |
| 21 | Hargreaves Nelson Casey "An abstract model for digital forensic analysis tools" systematic error mitigation | standard | S-038 | journal record |
| 22 | NIST "Ten years of computer forensic tool testing" Guttman Lyle | standard | S-041 | citation data |
| 23 | "Towards reliable digital forensics investigations through measurement science" WIREs Forensic Science | standard | S-039 | abstract |
| 24 | Schuster "Introducing the Microsoft Vista event log file format" Digital Investigation 2007 | standard | S-007 | DFRWS abstract page |
| 25 | evtxparser.com EVTX tampering what survives clearing event log evidence | standard | S-030/031 | pages NOT returned |
| 26 | "Tampered event logs and what survives" EVTX | standard | S-030/031 | pages NOT returned |
| 27 | svch0st Event Log Tampering Part 1 Disrupting the EventLog Service medium | standard | S-037 | via MITRE references only |
| 28 | Hayabusa Chainsaw evtx parser Rust crate omerbenamram dependency Plaso libevtx | standard | F, C | Rust crate docs, README |
| 29 | Chainsaw WithSecure evtx crate parser Hayabusa Yamato-Security uses evtx Rust Cargo.toml | standard | S-061 | Chainsaw README |
| 30 | Hayabusa evtx record carving slack space "-x" "--recover-records" option | standard | S-051 | wiki, issues #952 #1157 |
| 31 | learn.microsoft.com wevtutil clear-log epl export-log cl command reference | standard | S-055 | page text |
| 32 | learn.microsoft.com eventcreate command /ID /L /T /SO /D syntax event ID 1 to 1000 | standard | S-056 | page text |
| 33 | Plaso log2timeline winevtx parser libevtx pyevtx EVTX recovered records | standard | S-052 | source read |
| 34 | gentilkiwi mimikatz event::clear event::drop wiki module event | standard | S-057 | wiki, reference |
| 35 | gentilkiwi mimikatz latest release 2.2.0 2026 GitHub releases | standard | S-057 | releases page text |
| 36 | Joachim Metz "Common misconceptions about Windows EventLogs" osdfir | standard | S-053 | blog intro |
| 37 | Sophos T1070.001 Clear Windows Event Logs removal of evtx files community | standard | S-035, S-034, S-059 | pages |
| 38 | hlldz Invoke-Phant0m GitHub license commit last updated Windows Event Log service threads | standard | S-058 | README, mirror metadata |
| 39 | arXiv 2607.11086 MCP servers empirical security analysis | standard | DR-1, DR-2 | abstracts |
| 40 | arXiv 2505.23938 ChatGPT Windows desktop app forensic artifacts | standard | DR-3 | abstract |
| 41 | eprint.iacr.org 2026/2744 OR 2026/2653 constant-time compiler ML-KEM timing leakage | standard | DR-5, DR-6 | record pages |
| 42 | USENIX Security 2025 "Trust but Verify" paper | standard | DR-4 | abstract, artifact appendix |
| 43 | Same-day searches that found the IoI Framework, trackr.live, Velociraptor "Disabled Event Log files", EnScript EVTX finder, EVTXtract (via the queries in rows 25 and 26 and nearby) | standard | S-046..S-049, S-062 | leads; IoI pages fetched |

Direct fetches (page opened): Forensics Wiki EVTX page; Habr article; Rust evtx README (raw); IoI Framework index and AF-007 page; Velociraptor carve_evtx docs; EUDL PDF; Shin KoreaScience PDF; Hadi arXiv.

## Part B. NOT RUN (required by file 01 Section 5 and 12)

1. All 17 seed strings on IEEE Xplore, ACM DL, ScienceDirect/FSI:DI, SpringerLink, Google Scholar, arXiv search, DFRWS archive, dblp, Semantic Scholar. (Coverage from Part A is incidental: seeds 3 "EVTX file carving", 5 "deleted event log forensic recovery", 7 "SSD TRIM forensic recoverability" and 9 "digital forensic tool error rate reproducibility" were only touched indirectly.)
2. Snowballing (backward and forward) from S-022, S-025, S-026, S-027.
3. Theme G (tampering/timestamp-manipulation detection, e.g. DFRWS EU 2020), Theme I (statistical methods), Theme J (venue fit: recent DFRWS/WIFS/TrustCom): no searches run.
4. Grey literature monthly re-check of EvtxECmd, Rust evtx, Velociraptor, Hayabusa, Plaso changelogs (file 01 Section 8): first check done today (see CLAIMS_TO_VERIFY.md); schedule the next one.
5. Any "not found" statement below is a statement about the web index on 6 Dec 2026 only, not about the literature.

## Part C. "Not found" records (V13)

| What was looked for | Where / when | Result |
| --- | --- | --- |
| A published, systematic measurement of how many pre-clear EVTX records survive different clearing techniques | web queries 1-43, 6 Dec 2026 | not found in these searches (Arctic Wolf S-022: two incidents; S-027: one scenario; IoI S-046: detection only) |
| A tool that labels a recovered record as predating a specific logged clear event (1102/104) | tool docs read (S-023, S-051, S-052, S-002, S-024) | not found in these docs; Rust evtx and Plaso mark "recovered" records, which is related but not the same |
| Licence and file count of hayabusa-sample-evtx | query 8 | not found |
| Full text of S-007 body, S-039, S-041 | paywall / not fetched | not read |
| Merge/release version of Velociraptor PR #5063 | queries 4-5 | not found |

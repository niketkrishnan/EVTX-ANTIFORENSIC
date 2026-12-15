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

## Part A2. LIT-3 session, 9 Dec 2026 (branch task/LIT-3-database-sweep)

**Access statement (read first).** This session had the Anthropic `web_search`/`web_fetch` tools and a sandbox that can reach github.com only. It had NO access to IEEE Xplore, ACM DL, ScienceDirect/FSI:DI, SpringerLink, Google Scholar, arXiv search, dblp, Semantic Scholar or the DFRWS archive search as databases: `web_fetch` refuses any URL that was not already in a search result or the student's message, so database search-result pages and APIs could not be opened, and dfrws.org/researchgate.net blocked the fetcher (bot detection). Rows below are therefore **general web-index searches, not database queries**, and must not be counted toward the "17 seeds x 9 databases" requirement. The student supplied three PDFs by hand (S-007 full text, S-041 full text, S-027 v1 PDF), which is how sub-tasks 2 and 4 were closed.

| # | Query / action (exact) | Mode | Used for | Outcome |
| --- | --- | --- | --- | --- |
| 44 | DFRWS APAC 2026 Velociraptor detection engineering digital forensics unified methodology | standard | S-064 | dfrws.org entries and arXiv page found |
| 45 | fetch https://dfrws.org/?p=21453 (twice) | fetch | S-064 | abstract read; Downloads section has no readable link |
| 46 | "Velociraptor Unified Detection-Forensics Methodology" Forensic Science International Digital Investigation Prefetch T1016 bash history | extended | S-064 | same abstract; no full-text copy found; Pith page for arXiv version only |
| 47 | fetch https://arxiv.org/abs/2606.28812 | fetch | S-027 | v1 listing confirmed; two case studies (Prefetch/USN; WMI) |
| 48 | fetch dfrws.org/presentation/extending-detection-engineering-... | fetch | S-064 | BLOCKED (bot detection) |
| 49 | Schuster "Introducing the Microsoft Vista event log file format" pdf | standard | S-007 | DFRWS abstract page, Microsoft docs, Fox-IT post; no readable PDF |
| 50 | dfrws.org session-files paper-introducing_the_microsoft_vista_log_file_format.pdf Schuster file header chunk "next record" "oldest" EVTX | extended | S-007 | PDF URL and ResearchGate URL found, but both fetches BLOCKED (bot detection); student supplied the PDF |
| 51 | NIST IR 8354 Digital Investigation Techniques: A NIST Scientific Foundation Review | standard | S-065 | NIST pages and PDF found |
| 52 | fetch https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8354.pdf (token limit 30,000) | fetch | S-065 | read through Sec. 4.4; truncated before 4.5 |
| 53 | Windows event log tampering detection forensic | standard | Theme G | grey literature only (SIEM rules, Splunk/Elastic, a SANS paper S-066, WinEFP excerpt); no DFRWS EU 2020-type paper surfaced |
| 54 | Hughes Karabiyik "Towards reliable digital forensics investigations through measurement science" WIREs Forensic Science | standard | S-039 | abstract-level text only (zendy.io); full text paywalled; S-039 stays SNIPPET |
| 55 | Google Scholar: "Windows event log tampering detection" (as typed by the student, with quotes; no filter stated; seed 4) | Google Scholar, student-run, page of results pasted | Theme G | 9 results pasted (1 duplicate dropped). Selected: Palmbach & Breitinger 2020 (S-067). Leads only: Mishra & Sekar 2026, Zhao et al. 2025, Ahmad 2022, Chen 2025 (tamper-evident or collection tooling, not recovery). Screened out: Miroshnikov 2018 (book, kept as lead), Sreelekshmi 2025, Grimaila 2012, Liao 2024 (web tamper anomaly detection) |
| 56 | Google Scholar: "log tampering ground truth experiment (filter: from 2022; seed 15; student's transcription has a stray quote/backtick) | Google Scholar, student-run | Theme G | 9 results pasted (1 duplicate dropped); off-topic (image manipulation, sign language, robotics, traffic signs, log anomaly detection). Only Koisser & Sadeghi 2023 kept as a lead. Nothing on ground-truthed log tampering experiments |
| 57 | Google Scholar: "log clearing MITRE ATT&CK detection" (filter: since 2022; seed 11) | Google Scholar, student-run | Theme G | 10 results pasted (1 duplicate dropped); SIEM/ATT&CK detection systems and theses. Only Virkud et al. 2024 kept as a lead. None addresses recovery or survival of cleared logs |
| 58 | Backward snowball from the S-067 reference list (not a database query): Freiling & Hosch 2018; Conlan et al. 2016 | student-run, PDFs supplied 9 Dec 2026 | Themes F, G | both read in full (S-068, S-069); further leads listed in SOURCES.md |
| 59 | Koisser Sadeghi "Accountability of Things" tamper-evident logging smart devices arXiv 2308.05557 | standard (web) | Theme G lead screening | abstract read via aggregator pages; adjacent logging-design paper, kept as lead only (no ID) |
| 60 | IEEE Xplore: ("All Metadata":log tampering) AND ("All Metadata":ground truth experiment) (seed 15 as an advanced AND query; the student also ran the verbatim seed string `log tampering ground truth experiment` in IEEE Xplore with no results; filters not stated) | IEEE Xplore, student-run, 10 Dec 2026 | Theme G | No results found |
| 61 | IEEE Xplore: log clearing MITRE ATT&CK detection (seed 11) | IEEE Xplore, student-run, 10 Dec 2026 | Theme G | No results found |
| 62 | IEEE Xplore: digital forensics tool evaluation confidence interval (supplementary Theme I string suggested in chat; NOT one of the 17 seeds) | IEEE Xplore, student-run, 10 Dec 2026 | Theme I | No results found |
| 63 | IEEE Xplore: bootstrap forensic tool error rate (supplementary Theme I string; NOT a seed) | IEEE Xplore, student-run, 10 Dec 2026 | Theme I | 1 result: Wang Ziyi 2026, IEEE Access, forensic fingerprint matching with abstention and bootstrap CIs; kept as a methodological lead, not digital forensics |
| 64 | IEEE Xplore: inter-tool agreement digital forensics statistical (supplementary Theme I string; NOT a seed) | IEEE Xplore, student-run, 10 Dec 2026 | Theme I | No results found |
| 65 | IEEE Xplore BibTeX export of 7 records (file IEEE_Xplore_Citation_BibTeX_Download_2026_12_10_9_8_11.bib); the query that produced it was not stated, seed 4 "Windows event log tampering detection" (confirmed by the student 10 Dec 2026) | IEEE Xplore, student-run, 10 Dec 2026 | Theme G | Selected: GHOST 2026 (S-070). Leads only: eAudit 2024, Windows APT Warfare 2023 (book), Wang et al. 2026. Screened out: smart-meter spoofing, prompt-injection detection, zero-trust bastion |
| 66 | Google Scholar: digital forensics tool evaluation confidence interval (supplementary Theme I string, NOT a seed; filter: since 2022) | Google Scholar, student-run, 10 Dec 2026 | Theme I | 11 results pasted, first page. Leads only (citation level, not read): Brunty 2023 (WIREs Forensic Sci. 5(2) e1474, validation primer), Oliveira Jr. et al. 2022 (Forensic Science Review, digital forensics experimentation: analysis and recommendations), Saleem, Popov, Appiah-Kubi 2012 (ICDF2C, quantitative comparison of mobile forensic tools). Screened out: 8 medical/psychometrics/forensic-accounting hits |
| 67 | Google Scholar: EVTX recovery anti-forensic (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Hennelova 2025 (ARES), Shin & Park 2026 CAFE (S-071), Nabuurs 2025, Gunestas 2026 (S-072), Brandt Ramirez 2026 thesis |
| 68 | Google Scholar: Windows event log clearing recoverable evidence (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Paul 2026 (artefact survival, 49 intrusions), Pulls 2024 (logging strategies thesis); rest tamper-evident logging or LLM noise |
| 69 | Google Scholar: EVTX file carving (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Lee et al. 2023 (ReFS $LogFile wiping tools), Nabuurs 2025; no EVTX carving paper found; rest document/JPEG carving |
| 70 | Google Scholar: deleted event log forensic recovery (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Oh et al. 2022 (IEEE Access, file-system metadata recovery), Choi & Lee 2023, Salman 2023; no deleted-EVTX paper |
| 71 | Google Scholar: event log clearing incident response (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | nothing relevant (IR planning and LLM papers) |
| 72 | Google Scholar: SSD TRIM forensic recoverability (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Varghese 2022 (AUT thesis, TRIM and GC over time and usage), Zhetpisbayeva 2025, Hweidi 2023, Srinivasan 2025; relevant to RQ3 |
| 73 | Google Scholar: forensic tool validation event logs (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Vanini et al. 2024 (time anchors), Hargreaves et al. 2024 (S-038 already), Goebel 2022 ForTrace; no EVTX tool validation paper |
| 74 | Google Scholar: digital forensic tool error rate reproducibility (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Brunty 2023, Horsman 2024, Stoykova & Franke 2023, Chae 2026, Ismail 2024; mostly validation frameworks |
| 75 | Google Scholar: Windows event log anti-forensics evaluation (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Hennelova 2025, AlHarbi 2022, Okoye 2026 SoK, Gonzalez Arias 2024 review, Lowetz 2024 |
| 76 | Google Scholar: Volume Shadow Copy event log recovery (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | all 11 hits off-topic (one run-together paste); nothing on shadow-copy EVTX recovery |
| 77 | Google Scholar: unallocated space file carving success rate (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Boiko 2023, Alzaabi 2025, Dahlan 2024, Abdillah 2022 (carving tool comparisons); none about logs |
| 78 | Google Scholar: forensic tool version regression results differ (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | all off-topic (medical, DNA, accounting) except Waseem 2026 (file type identification comparison); no tool version regression paper |
| 79 | Google Scholar: N-version forensic tool agreement (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Nordvik & Axelsson 2022 (exFAT timestamp handling across implementations); rest smart-contract/other noise |
| 80 | Google Scholar: digital forensics anti-forensic techniques survey (no filter stated; first page) | Google Scholar, student-run, 10 Dec 2026 | Themes A-F, I | Mohammad 2024, Surakanti 2025, Gonzalez Arias 2024, Hennelova 2025, Asim 2025; surveys only |
| 81 | EVTX recovery anti-forensic log clearing recoverable records (seeds 1, 2, 5) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Nothing new beyond S-022, S-050, MITRE T1070.001, CAR-2016-04-002. No peer-reviewed measurement of post-clear survival |
| 82 | Windows event log anti-forensics evaluation forensic tools detect cleared logs (seed 10) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G | Only detection rules (Elastic), IoI AF-007 (already S-046), HTB blog. Nothing new |
| 83 | Volume Shadow Copy event log recovery cleared evtx forensic (seed 12) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Practitioner/teaching material only; Kobayashi & Suzuki, Black Hat USA 2018 (lead L-1). No peer-reviewed VSS-for-cleared-EVTX measurement |
| 84 | differential testing digital forensic parsers disagree same evidence different results (seeds 14, 16) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I | Leads L-2 (Yutin 2020), L-3 (Woods LangSec 2023); Hargreaves/Nelson/Casey = already S-038; Craiger 2011 = S-076 |
| 85 | unallocated space file carving success rate evaluation fragmented recovery (seed 13) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Garfinkel 2007 already in SOURCES; leads L-4 (DTIC ADA550119 carver evaluation, NIST CFReDS carving images) |
| 86 | digital forensic tool error rate reproducibility versions results differ (seed 9) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I | Craiger et al. 2011 NIJ (S-076); Hargreaves/Nelson/Casey (S-038) |
| 87 | digital forensics anti-forensic techniques survey taxonomy 2025 (seed 17) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G | Schneider et al. SoK arXiv:2604.05770 (S-077, read in full); leads L-5 (Gonzalez Arias 2024 already a lead; Springer s10207-025-01131-y; DFRWS USA 2026 mobile SoK; Bhanu Prakash 2026) |
| 88 | fetch https://arxiv.org/html/2604.05770v2 | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G | Full text read. 123 papers, search ended July 2024; no EVTX-recovery paper in its corpus text; states a gap in using anti-forensic tools for tool testing |
| 89 | EVTX slack space cleared log records recovery research 2026 chunk carving tool comparison (extended) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | EvtxECmd --rr (S-078), Hayabusa-evtx issue #101 (S-079), Rust evtx PR #318 / pyevtx-rs PR #56 (S-080), Velociraptor PR #5063 (already S-024) |
| 90 | fetch https://github.com/Yamato-Security/hayabusa-evtx/issues/101 | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Full page read: crafted-chunk test on samples/security.evtx, issue opened 26 Nov 2026, backlog, no maintainer reply. NOT a real-world measurement |
| 91 | fetch https://github.com/EricZimmerman/evtx | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Stored copy dated 22 Oct 2026 shows 2026.10.0 without --rr; does not contradict S-078 (later release) |
| 92 | EvtxECmd 2026.11 release --rr recover records Recovered column ClearedChunk (extended) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | ChangeLog page, README, PR #268 text and commit list all show 2026.11.0 with --rr. Not run by anyone yet. See S-078 |
| 93 | forensic tool validation event logs EVTX parser comparison accuracy study (seed 8) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I | NCC/Fox-IT 2019 (already S-001); Corrobora (S-073). Nothing new |
| 94 | Shin 2016 EVTX recovery carving citing works (forward snowball) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F | Shin 2016 and Xu 2018 pages found (S-025, S-026 already); Lee et al. 2023 cites Shin 2016. No new EVTX carving paper found. Not a citation-index query |
| 95 | Windows event log tampering benchmark dataset ground truth anti-forensic evaluation 2026 (extended; seeds 11, 15) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G | CAFE (S-071), HunterAgent (S-028) already in repo; no new ground-truthed log-tampering recovery study |
| 96 | SSD TRIM garbage collection forensic recoverability deleted files study 2025 2026 (seed 7) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | D | S-043, S-044 already in repo; two low-quality 2025-26 TRIM experiments (Research Square preprint; a Sept 2026 Windows 11 TRIM paper on an unrecognised host) noted as leads only |
| 97 | fetch https://www.ojp.gov/pdffiles1/nij/grants/311530.pdf | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I | Craiger et al. 2011 main report read (appendix survey pages not read). Upgrades S-076 to VERIFIED |
| 98 | fetch https://apps.dtic.mil/sti/pdfs/ADA550119.pdf | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | A-F / I | Identified as Courrejou & Garfinkel 2011, NPS-CS-11-006; read in full (S-081) |
| 99 | Wundram Freiling Moch Anti-forensics next step digital forensics tool testing IMF 2013 (extended) | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G / I | Bibliographic record (dblp, Semantic Scholar) and secondary descriptions only; paper is closed access (S-082) |
| 100 | Horsman 2024 Sources of error in digital forensics | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I | Abstract + two secondary summaries; open-access PDF exists at Cranfield, not read (S-083) |
| 101 | Horsman 2024 template for creating and sharing ground truth data | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | I / ledger design | Abstract + intro text; Appendix S1 template not read (S-084). Also surfaced Lyle & Horsman 2021 (S-085) and OSAC dataset guidelines 2022 (S-086) |
| 102 | Nabuurs ransomware encryption techniques forensic evidence availability | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | D / G | Abstract only (S-087) |
| 103 | Hennelova Markova Sokol impact of anti-forensic techniques data-driven digital forensics | Advisor chat session, web search/fetch only, 12 Dec 2026 -- NOT a database query | G | No full text reachable; only dblp entry and student-thesis pages. S-075 stays abstract-only. Also surfaced Springer IJIS 2025 SLR (S-088) |

## Part B. NOT RUN (required by file 01 Section 5 and 12)

1. All 17 seed strings on IEEE Xplore, ACM DL, ScienceDirect/FSI:DI, SpringerLink, Google Scholar, arXiv search, DFRWS archive, dblp, Semantic Scholar. (Coverage from Part A is incidental: seeds 3 "EVTX file carving", 5 "deleted event log forensic recovery", 7 "SSD TRIM forensic recoverability" and 9 "digital forensic tool error rate reproducibility" were only touched indirectly.)
2. Snowballing (backward and forward) from S-022, S-025, S-026, S-027.
3. Theme G (tampering/timestamp-manipulation detection, e.g. DFRWS EU 2020), Theme I (statistical methods), Theme J (venue fit: recent DFRWS/WIFS/TrustCom): no searches run.
4. Grey literature monthly re-check of EvtxECmd, Rust evtx, Velociraptor, Hayabusa, Plaso changelogs (file 01 Section 8): first check done today (see CLAIMS_TO_VERIFY.md); schedule the next one.
5. Any "not found" statement below is a statement about the web index on 6 Dec 2026 only, not about the literature.

### Part B status after LIT-3 (updated 10 Dec 2026)
0. **10 Dec 2026: the student stopped running manual searches (rows 67-80 were the last ones). Remaining searching is done by Claude through web search only, which is not database coverage and is logged as such. Google Scholar is now covered for the 14 repo seeds listed in this log; the other 8 databases have not been queried.**
1. Seed strings x 9 databases: **still NOT run as database queries.** Needs a human with institutional access (university library proxy) for IEEE Xplore, ACM DL, ScienceDirect, SpringerLink, plus Google Scholar, dblp, Semantic Scholar and the DFRWS archive search. Only one Theme G web query (row 53) and none for Themes I and J were run.
2. Snowballing from S-022, S-025, S-026, S-027: **not done** (needs Google Scholar / Semantic Scholar citation views).
3. Theme G: IEEE Xplore done for seeds 4, 11, 15 (rows 60, 61, 65); Google Scholar done for seeds 4, 15 and 11 (rows 55-57, first page only, student-run) and its follow-up reading is complete (S-067, S-068, S-069); other databases not run. Theme I: IEEE Xplore only, with three supplementary strings (rows 62-64); Theme J: not run.
4. S-039 full text: closed 9 Dec 2026 via student screenshots (note S-039). S-041: closed. NIST IR 8354: closed 9 Dec 2026 via student-supplied PDF (S-065; Chapter 5 keyword-searched only).
5. DFRWS APAC 2026 full text: not obtained (S-064).

## Part C. "Not found" records (V13)

| What was looked for | Where / when | Result |
| --- | --- | --- |
| A published, systematic measurement of how many pre-clear EVTX records survive different clearing techniques | web queries 1-43, 6 Dec 2026 | not found in these searches (Arctic Wolf S-022: two incidents; S-027: one scenario; IoI S-046: detection only) |
| A tool that labels a recovered record as predating a specific logged clear event (1102/104) | tool docs read (S-023, S-051, S-052, S-002, S-024) | not found in these docs; Rust evtx and Plaso mark "recovered" records, which is related but not the same |
| Licence and file count of hayabusa-sample-evtx | query 8 | not found |
| Full text of S-007 body, S-039, S-041 | paywall / not fetched | not read |
| Merge/release version of Velociraptor PR #5063 | queries 4-5 | not found |
| Full text of the DFRWS APAC 2026 Velociraptor paper | web queries 44-48, 9 Dec 2026 | not found in these searches; dfrws.org blocked the fetcher |
| Theme G peer-reviewed paper on detecting EVTX/timestamp tampering | web query 53 and Google Scholar rows 55-57, 9 Dec 2026 | closest hit is S-067 (NTFS timestomping with event logs as a corroborating artifact); no paper found in these searches on detecting EVTX tampering by record-ID gaps or on recovering cleared EVTX |
| Open-access full text of S-039 | web query 54, 9 Dec 2026 | not found in this search; later supplied by the student as screenshots |
| IEEE Xplore results for seed 15 (as an AND query) and seed 11 | rows 60-61, 10 Dec 2026 | not found in IEEE Xplore searches on 10 Dec 2026; strict AND queries return nothing easily, so this is weak evidence and broader variants are still to be run |
| IEEE Xplore results for three supplementary Theme I strings | rows 62-64, 10 Dec 2026 | not found in IEEE Xplore searches on 10 Dec 2026 (only a fingerprint paper for row 63) |
| Follow-up reading, 10 Dec 2026 (student-supplied PDFs and pasted abstract) | CAFE (S-071), Indicator of Inconsistency (S-072), Paul 2026 (S-074) read in full; Hennelova 2025 abstract only (S-075). Searches by Claude on 10 Dec 2026 (web index only, not database queries): CAFE, Indicator of Inconsistency, Paul 2026 title, each found its record; the Paul title search returned only unrelated fileless-malware pages, which is why the PDF was needed. |


### Part B status after LIT-4 (advisor sweep, 12 Dec 2026)
Rows 81-96 were run in an advisor chat session with web search/fetch only. **They are not database queries and do not count toward the 17 seeds x 9 databases requirement.** Seeds touched by web query this session: 1, 2, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 (plus forward-snowball attempts for S-025/S-026). Seeds 3, 4, 6 were not re-run (student ran 3/4 earlier). Still outstanding: the 9-database sweep (needs institutional access) and true citation-index snowballing (Google Scholar / Semantic Scholar "cited by").
Most important result: EvtxECmd 2026.11.0 (already the lab version) has a `--rr` slack/cleared-chunk option that no run has used yet (S-078, CLAIMS_TO_VERIFY section F).


### LIT-4b addendum (second advisor pass, 12 Dec 2026)
Rows 97-103: reading of leads that were reachable by fetch or search. **Not attempted this session** (no usable open source found or not searched): Okoye et al. 2026 SoK, Nordvik & Axelsson 2022, Lee et al. 2023 (ReFS $LogFile), Stoykova & Franke 2023, Savoldi et al. 2012, Lees 2013, Schmitt 2018, Kobayashi & Suzuki 2018, Yutin 2020, Woods 2023. Hennelova 2025 full text could not be reached.

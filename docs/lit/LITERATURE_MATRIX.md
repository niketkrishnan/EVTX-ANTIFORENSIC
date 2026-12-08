> Scope note: this project (see `docs/DESIGN.md` Section 5.3) uses EvtxECmd/evtx, Rust evtx/evtx_dump, libevtx, and Velociraptor `carve_evtx` as its recovery-tool set. Hayabusa, Chainsaw and Plaso rows below are NOT part of this project's tool matrix — they are kept here only as related-work/independence-check context (e.g. "Plaso wraps libevtx" is already a stated independence rule in DESIGN.md 5.3) and as evidence for the novelty assessment (more implementations now flag recovered records). Do not add them to `docs/TOOLS.md` without a DECISIONS.md entry explaining why.

# LITERATURE_MATRIX.md

Prepared 6 Dec 2026 by a Claude session working from web search/fetch only (no database access, no repo access). One row per source. Labels follow file 01: VERIFIED, SNIPPET, SECONDHAND, UNVERIFIED, INFERENCE. A bracket after VERIFIED says how much was actually read; always read that bracket before citing. S-001 to S-045 reuse the IDs from `LITERATURE_CHECK_REPORT.md`; S-046 to S-063 are new; DR-n rows are the decision-record sources (map them to S-017 to S-021 against `docs/SOURCES.md`, which I did not have; S-042 was not visible to me either).

Relevance code: y = covers it substantially, p = partly, n = no, ? = unchecked. C1..C5 are the contributions in file 01 Section 7.

| ID | Citation | Themes | Type | Read depth / access | Relevance | Status | DOI / URL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S-001 | NCC Group / Fox-IT, 'Export corrupts Windows Event Log files', 4 Jun 2019 | A,C | vendor/practitioner | full (first pass, per LITERATURE_CHECK_REPORT); snippets re-seen 6 Dec 2026 | C1 n, C3 p (export rewrites IDs: harness confounder) | VERIFIED | https://www.nccgroup.com/research/export-corrupts-windows-event-log-files/ |
| S-002 | Zimmerman, evtx/EvtxECmd release 2026.10.0, 16 Oct 2026, commit ca55782 | C,F | tool changelog | release page + project changelog read 6 Dec 2026 | C3 y, C5 p | VERIFIED | https://github.com/EricZimmerman/evtx/releases/tag/2026.10.0 |
| S-003 | omerbenamram/evtx PR #330 (175 records) | C | tool PR | full (first pass, per report); not re-opened | C3 y | VERIFIED | https://github.com/omerbenamram/evtx |
| S-007 | Schuster, 'Introducing the Microsoft Vista event log file format', DFRWS USA 2007; Digit. Invest. 4(S), 65-72 | A,C | peer-reviewed | DFRWS abstract page read; paper body NOT read | C2 p (mechanism background) | VERIFIED (abstract only) | dblp/ScienceDirect pii S1742287607000424; DOI not seen |
| S-009 | Murphey, 'Automated Windows event log forensics', Digit. Invest. 4, 92-100 (2007) (NT5 .evt, not EVTX) | A,C | peer-reviewed | reference-list entry only | none | SECONDHAND | not seen |
| S-022 | Arctic Wolf (Pixley, Draeger), 'Windows Event Log Cleared? Think Outside the Box', 19 Nov 2026 | B,C | vendor | full (first pass, per report); snippets re-seen | C1 p, C2 p, C3 p, C5 p | VERIFIED | https://arcticwolf.com/resources/blog/windows-event-log-cleared-think-outside-the-box/ |
| S-023 | omerbenamram/evtx README (master, fetched 6 Dec 2026; benchmark section cites evtx 0.12.2) | C,F | tool docs | full README read | C3 y, C5 p | VERIFIED | https://raw.githubusercontent.com/omerbenamram/evtx/master/README.md |
| S-024 | Velociraptor docs, carve_evtx plugin (VQL reference; banner mentions 0.77.3); PR #5063 not opened | C | tool docs | docs page read; PR page NOT retrieved | C3 y, C5 p | VERIFIED (docs only) | https://docs.velociraptor.app/vql_reference/parsers/carve_evtx/ |
| S-025 | Shin, Cheon, Kim, 'Study on Recovery Techniques for the Deleted or Damaged Event Log (EVTX) Files', J. KIISC 26(2), 387-396, Apr 2016 | C | peer-reviewed (Korean) | full text read (Korean; machine-legible) | C3 p | VERIFIED | 10.13089/JKIISC.2016.26.2.387 |
| S-026 | Xu, Sun, Zheng, Qiao, Wu, Shi, Ge, Yang, 'A Novel File Carving Algorithm for EVTX Logs', ICDF2C 2017, LNICST 216, 97-105 (2018) | C | peer-reviewed | full text read (EUDL PDF) | C3 p | VERIFIED | 10.1007/978-3-319-73697-6_7 |
| S-027 | Raesa, Nambiar, Dawoonauth, Kumar, Cohen, Singh, 'Extending Detection Engineering to Digital Forensics: The Velociraptor Unified Detection-Forensics Methodology', arXiv:2606.28812 (27 Jun 2026) | B,G | preprint (submitted to FSI:DI); a DFRWS APAC 2026 entry with the same authors exists | full text read (arXiv version) | C1 p (one scenario), C4 p | VERIFIED | arXiv:2606.28812 |
| S-028 | Zhao, Zhang, Gai, Liu, Wei, Wang, HunterAgent, arXiv:2605.29269 (28 May 2026) | H | preprint | full text fetched and read (some sections skimmed) | none (AI reconstruction; simulated wiping) | VERIFIED | arXiv:2605.29269 |
| S-029 | Tan, Guo, Brierley, Luo, Singer, Anagnostopoulos, 'SynthChain...' / 'An Empirical Study of Observability Limits in Advanced Software Supply Chain Attacks', arXiv:2603.16694; CCS '26 | H,E | preprint + accepted CCS '26 | v1 HTML partial + final-version intro snippets | none (adjacent: multi-source ground-truth benchmark) | VERIFIED (partial) | arXiv:2603.16694 |
| S-030 | evtxparser.com blog post (tampering, what survives) | B,C | vendor (viewer site) | not reachable | unknown | UNVERIFIED | (URL in report) |
| S-031 | evtxparser.com blog post (tampered event logs) | B,C | vendor (viewer site) | not reachable | unknown | UNVERIFIED | (URL in report) |
| S-032 | Forenza, EVTX subsystem overview | A | vendor | not opened | unknown | SNIPPET | https://forenza.io/windows-eventlog-channel-evtx-overview/ |
| S-033 | Windows IR blog (Carvey), 'Event Logs' (2016) | B,C | practitioner | search snippet only | C3 n | SNIPPET | (URL in report) |
| S-034 | MITRE ATT&CK T1070.001 Clear Windows Event Logs | B | knowledge base | page text read (unversioned; record version when citing) | C1 n | VERIFIED | https://attack.mitre.org/techniques/T1070/001 |
| S-035 | Sophos community, 'T1070.001 - removal of .evtx files' | B | vendor/practitioner | page text read | C1 n (technique source) | VERIFIED | https://community.sophos.com/intercept-x-endpoint/i/att-ck/t1070-001---indicator-removal-on-host-clear-windows-event-logs---removal-of-evtx-files |
| S-036 | Medium, 'Windows Event Log Manipulation: From wevtutil to Invoke-Phant0m' | B | practitioner | not opened | unknown | UNVERIFIED | (URL in report) |
| S-037 | svch0st, 'Event Log Tampering Part 1: Disrupting the EventLog Service', Medium, 30 Sep 2020 | B | practitioner | not opened; existence via MITRE T1562.002 references | none | SECONDHAND | https://medium.com/@7a616368/event-log-tampering-part-1-disrupting-the-eventlog-service-8d4b7d67335c |
| S-038 | Hargreaves, Nelson, Casey, 'An abstract model for digital forensic analysis tools', FSI:DI 48 (2024) 301679 | E | peer-reviewed (open access) | abstract + background read | none (method: error classes) | VERIFIED (partial) | 10.1016/j.fsidi.2023.301679 |
| S-039 | Hughes, Karabiyik, 'Towards reliable digital forensics investigations through measurement science', WIREs Forensic Sci. (2020) | E | peer-reviewed | abstract only | none (supports reference-data need) | SNIPPET | DOI seen in search (10.1002/wfs2.1367): verify on publisher page |
| S-040 | James, Lopez-Fernandez, Gladyshev, 'Measuring accuracy of automated parsing and categorization tools...', ICDF2C 2013 (2015); arXiv:1502.05186 | E | peer-reviewed + preprint | abstract/intro/tables read | none (method: precision/recall vs derived gold standard) | VERIFIED (partial) | arXiv:1502.05186 |
| S-041 | Guttman, Lyle, Ayers, 'Ten years of computer forensic tool testing', Digital Evidence and Electronic Signature Law Review 8 (2011) | E | peer-reviewed | first page/abstract only | none (CFTT method) | SNIPPET | (NIST/journal page) |
| S-043 | Hadi, Ullah, Harris, 'SSD Forensic: Evidence Generation And Forensic Research On Solid State Drives Using Trim Analysis', arXiv:2307.10192 (10 Jul 2023) | D | preprint | full text read | none (validity-threat background) | VERIFIED | arXiv:2307.10192 |
| S-044 | AUT MInfoSec&DF thesis on TRIM/GC recoverability vs time and disk usage (author name not seen), handle 10292/15501 | D | thesis | abstract + metadata only | none | SNIPPET | https://openrepository.aut.ac.nz/handle/10292/15501 |
| S-045 | Joun et al., data remnants of Microsoft 365 documents, FSI:DI 46 (2023) 301612 | D? | peer-reviewed | not opened | none likely | UNVERIFIED | (URL in report) |
| S-046 | IoI Framework (ioi-framework.github.io): case catalogue; case AF-007 (wevtutil cl Security, detect via 1102 + USN) | B,G,F | community catalogue | index + case page read | C1 p (ground-truth criteria + bundles; detection not recovery) | VERIFIED | https://ioi-framework.github.io/cases/ |
| S-047 | trackr.live, 'EventRecordID Gaps Catch Crude Deletion...' (practitioner) | B,G | practitioner | search snippet | C5 p | SNIPPET | https://www.trackr.live/?p=1353 |
| S-048 | Velociraptor blog, 'Disabled Event Log files' (29 Jan 2021) | B,G | practitioner | search snippet | none | SNIPPET | docs.velociraptor.app (blog) |
| S-049 | EVTX Log Entry Finder (EnScript, OpenText marketplace) | C | commercial tool listing | search snippet | C3 p | SNIPPET | (marketplace listing) |
| S-050 | Positive Technologies ESC IR (rayhunt454), 'Recovering EVTX records: carving techniques', Habr, 8 Oct 2026; go-evtx-carver | A,C | vendor | full read | C3 p (carving method; tool table now partly outdated) | VERIFIED | https://habr.com/en/companies/pt/articles/1091918/ |
| S-051 | Hayabusa (Yamato-Security): README, Usage Examples wiki, issues #952 and #1157 | C,F | tool docs/issues | README + wiki + issue text read | C3 y, C5 ? | VERIFIED | https://github.com/Yamato-Security/hayabusa |
| S-052 | Plaso winevtx parser (log2timeline/plaso), pyevtx/libevtx | C | tool source | source + docs read | C3 y, C5 p | VERIFIED | https://github.com/log2timeline/plaso |
| S-053 | Metz, 'Common misconceptions about Windows EventLogs', osdfir blog, 30 Oct 2021 | A | practitioner | intro + misconception 1 read | none (ledger design) | VERIFIED (partial) | https://osdfir.blogspot.com/2021/10/common-misconceptions-about-windows.html |
| S-054 | Forensics Wiki, 'Windows XML Event Log (EVTX)' | A,C | wiki | full page read | C3 p (parser-differences statements) | VERIFIED (wiki) | https://forensics.wiki/windows_xml_event_log_(evtx)/ |
| S-055 | Microsoft Learn, wevtutil | B | vendor docs | page text read | C1 n | VERIFIED | https://learn.microsoft.com/windows-server/administration/windows-commands/wevtutil |
| S-056 | Microsoft Learn, eventcreate | B | vendor docs | page text read | C1 n (ledger marker design) | VERIFIED | https://learn.microsoft.com/windows-server/administration/windows-commands/eventcreate |
| S-057 | Mimikatz (gentilkiwi) wiki/releases: event::clear, event::drop; last tagged release 2.2.0 20220919 | B | tool docs | wiki + releases text read | C1 n | VERIFIED (partial) | https://github.com/gentilkiwi/mimikatz |
| S-058 | hlldz/Phant0m (archived; last push 2023-09-21 per mirror) and Insomniac Security note (27 Aug 2017) | B | tool repo + practitioner | README + blog text read | C1 n | VERIFIED (README); blog SECONDHAND-grade claim | https://github.com/hlldz/Phant0m |
| S-059 | Elastic prebuilt rule 'Clearing Windows Event Logs' (rule version 322/323) | B | vendor detection rule | page text read | none | VERIFIED | https://www.elastic.co/docs/reference/security/prebuilt-rules/rules/windows/defense_evasion_clearing_windows_event_logs |
| S-060 | MITRE ATT&CK T1562.002 Disable Windows Event Logging | B | knowledge base | snippets only | none | SNIPPET | https://attack.mitre.org/techniques/T1562/002/ |
| S-061 | Chainsaw (WithSecure Labs) README | C,F | tool docs | README text read | C3 ? (wraps Rust evtx crate) | VERIFIED (partial) | https://github.com/WithSecureLabs/chainsaw |
| S-062 | EVTXtract (Ballenthin; fork seen at XORwell/EVTXtract), carving/reconstruction from raw images | C | tool repo | README snippet | C3 p | SNIPPET | https://github.com/williballenthin/EVTXtract (upstream not opened) |
| S-063 | Velociraptor Exchange artifacts Windows.EventLogs.Hayabusa and Server.Analysis.Windows.EventLogs.HayabusaEngine | C,F | tool docs | artifact page text read | C3 p (harness pitfalls) | VERIFIED | https://docs.velociraptor.app/exchange/artifacts/pages/server.analysis.windows.eventlogs.hayabusaengine/ |
| DR-1 | Chen et al., 'Rethinking MCP Security...', arXiv:2607.11086 (13 Jul 2026) | decision record | preprint | abstract+intro read | none | VERIFIED | 10.48550/arXiv.2607.11086 |
| DR-2 | Hasan, Li, Fallahzadeh, 'MCP at First Glance...', arXiv:2506.13538 | decision record | preprint | abstract+intro read | none | VERIFIED | arXiv:2506.13538 |
| DR-3 | Kankanamge et al., 'Digital Forensic Investigation of the ChatGPT Windows Application', arXiv:2505.23938 (29 May 2025) | decision record | preprint | abstract+intro read | none | VERIFIED | 10.48550/arXiv.2505.23938 |
| DR-4 | Huang et al., 'Trust but Verify: An Assessment of Vulnerability Tagging Services', USENIX Security 2025 | decision record; method analogue (E) | peer-reviewed | abstract + artifact appendix read | none (method analogue) | VERIFIED | https://www.usenix.org/conference/usenixsecurity25/presentation/huang-szu-chun |
| DR-5 | Anne, 'Phantom Timing Leaks on Cortex-M4...', IACR ePrint 2026/2744 | decision record | preprint | record page read | none | VERIFIED | https://eprint.iacr.org/2026/2744 |
| DR-6 | Liu et al., 'Analyzing Compiler-induced Constant-time Violations with Compiler at Scale', IACR ePrint 2026/2653; IEEE S&P 2027 | decision record | preprint/accepted | record page read | none | VERIFIED | https://eprint.iacr.org/2026/2653 |

## Status counts (computed from the table above)

| Label | Count |
| --- | --- |
| VERIFIED | 36 |
| SNIPPET | 10 |
| SECONDHAND | 2 |
| UNVERIFIED | 4 |
| INFERENCE | 0 |
| Total rows | 52 |

Note: 'VERIFIED' rows include several read only partly (abstract, intro, or docs page). Per file 01 Section 12, no source cited in the paper may stay SNIPPET; the SNIPPET and UNVERIFIED rows above must be read or dropped before citing.

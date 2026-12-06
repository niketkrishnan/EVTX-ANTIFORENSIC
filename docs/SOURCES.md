# Sources

Format: `S-nnn | citation | URL | accessed | notes (license, version, relevance)`

| ID | Citation | URL | Accessed | Notes |
| --- | --- | --- | --- | --- |
| S-001 | Arctic Wolf (Pixley, Draeger), "Windows Event Log Cleared? Think Outside the Box", 19 Nov 2026 | https://arcticwolf.com/resources/blog/windows-event-log-cleared-think-outside-the-box/ | pending | Key prior-art anchor. Project must not claim this finding as novel. Read in full per master doc. |
| S-002 | NCC Group, "Export corrupts Windows Event Log files", 2019 | https://www.nccgroup.com/research/export-corrupts-windows-event-log-files/ | pending | wevtutil/Event Viewer export timestamp/record-ID corruption. |
| S-003 | EvtxECmd / evtx library release 2026.10.0 | https://github.com/EricZimmerman/evtx/releases | pending | New parser; ~331,000 more records over 1,039 logs; HiddenRecord flag for DanderSpritz-hidden records. |
| S-004 | Rust evtx PR #330 (resync past corrupt record header), merged 30 Oct 2026 | https://github.com/omerbenamram/evtx/pull/330 | pending | Recovers 175 more records across 3 test samples; libevtx 20260705 still stops at the bad record. |
| S-005 | Velociraptor carve_evtx PR | https://github.com/Velocidex/velociraptor/pull/5063 | pending | Check merge status (P0-4). |
| S-006 | Schuster, "Introducing the Microsoft Vista event log file format", DFRWS 2007 | https://dfrws.org/sites/default/files/session-files/2007_USA_paper-introducing_the_microsoft_vista_log_file_format.pdf | pending | Format background. |
| S-007 | Shin, Cheon, Kim, "Study on Recovery Techniques for the Deleted or Damaged Event Log (EVTX) Files", J. KIISC 26(2), 2016 | https://koreascience.kr/article/JAKO201615139871231.pdf | pending | Recovery technique background. |
| S-008 | "A Novel File Carving Algorithm for EVTX Logs", ICDF2C 2017 | https://link.springer.com/10.1007/978-3-319-73697-6_7 | pending | Carving background. |
| S-009 | MITRE ATT&CK T1070.001 (Clear Windows Event Logs) | https://attack.mitre.org/techniques/T1070/001 | pending | Threat model reference. |
| S-010 | EVTX-ATTACK-SAMPLES | https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES | pending | Tier 2 corpus. Licence GPL-3.0 (re-verify, P0-6). |
| S-011 | Nextron evtx-baseline | https://github.com/NextronSystems/evtx-baseline | pending | Tier 2 corpus. Licence Apache-2.0 (re-verify, P0-6). |
| S-012 | SSD/TRIM recoverability: Hadi et al., arXiv 2307.10192 | https://arxiv.org/abs/2307.10192 | pending | Validity-threat background for Phase C config matrix. |
| S-013 | NIST CFTT forensic tool validation methodology | see master doc Section 12 | pending | S-038 to S-041 range reserved per master doc; renumber if conflicting. |

Note: `LITERATURE_CHECK_REPORT.md` (6 Dec 2026) referenced throughout the master doc and execution instructions has not been provided to this chat yet — upload it so the full source register and novelty table can be merged in here.

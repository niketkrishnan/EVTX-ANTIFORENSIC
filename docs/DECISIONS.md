# Decisions

Format: `D-nnn | date | decision | rationale | who approved`

| ID | Date | Decision | Rationale | Approved by |
| --- | --- | --- | --- | --- |
| D-001 | 2026-12-06 | Project reworked from "Same Log, Different Answers" (parser divergence) to "Erased but not gone" (anti-forensic recoverability). Old TASKLOG/EVIDENCE/DECISIONS from the prior framing are NOT carried forward into this repo. | Literature check found parser-divergence findings already documented (NCC Group 2019; EvtxECmd/Rust-evtx changelogs). See master doc Section 2–3 and `LITERATURE_CHECK_REPORT.md` (not yet in this repo — pending upload). | Student (per master doc) |
| D-002 | 2026-12-06 | Fresh GitHub repo will be created for this reworked project rather than reusing an existing one. | Student confirmed no existing repo for this phase. | Student |
| D-003 | 2026-12-06 | Claude (chat) is acting as Executor B (Linux side: schema, adapters, analysis, corpus manifests) and as Advisor (recording), building deliverables in its own sandbox. Windows lab tasks (P0-2, Phase T) are written as scripts for the student/Executor A to run on the actual VM; Claude cannot execute these itself. | No Windows VM available to Claude; network/compute constraints of the chat environment. | Pending student confirmation |

| D-004 | 2026-12-07 | Windows lab VM built with VirtualBox (NK already had it installed). Image: **Windows Server 2022 Standard Evaluation, Desktop Experience** (not Windows 10 -- Microsoft's Evaluation Center no longer offers a standalone Windows 10 Enterprise download; not Windows 11 -- avoids VirtualBox TPM/Secure Boot complications). First build attempt defaulted to **Server Core** (no GUI) via VirtualBox's unattended-install edition picker defaulting incorrectly; VM was deleted (Remove -> Delete All Files) and rebuilt selecting the "(Desktop Experience)" edition explicitly. | Server 2022 Eval: confirmed available, 180-day window, no TPM/Secure Boot setup needed, and nothing in this project's audit/event requirements is desktop-vs-server-specific. Desktop Experience chosen over Core purely for ease of interactive work (Event Viewer GUI, easier to screenshot/verify things). | Student |
| D-005 | 2026-12-07 | `Microsoft-Windows-TaskScheduler/Operational` log does NOT capture scheduled task creation/deletion by default (only execution: event IDs 100/102/200/201 etc.) -- "All Tasks History" is off by default in Windows. Scheduled task create/delete is instead captured as **Security log events 4698/4699**, audited under the "Other Object Access Events" subcategory. First P0-2 verification attempt checked the Operational log and got a false "No events were found" before this was caught. | Direct empirical finding from P0-2 verification (not something assumed from documentation) -- matters for Phase T's ledger and the disagreement-aware checker if scheduled-task-based persistence/cleanup needs detecting later. | Confirmed via direct testing in the lab VM |

## Open questions pending student/advisor input

- Mimikatz `event::clear` — institution policy not yet confirmed (P0-5).
- Repo is now created, public, and pushed (`https://github.com/niketkrishnan/EVTX-ANTIFORENSIC`) -- this line is now resolved, kept here for history.

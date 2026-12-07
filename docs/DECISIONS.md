# Decisions

Format: `D-nnn | date | decision | rationale | who approved`

| ID | Date | Decision | Rationale | Approved by |
| --- | --- | --- | --- | --- |
| D-001 | 2026-12-06 | Project reworked from "Same Log, Different Answers" (parser divergence) to "Erased but not gone" (anti-forensic recoverability). Old TASKLOG/EVIDENCE/DECISIONS from the prior framing are NOT carried forward into this repo. | Literature check found parser-divergence findings already documented (NCC Group 2019; EvtxECmd/Rust-evtx changelogs). See master doc Section 2–3 and `LITERATURE_CHECK_REPORT.md` (not yet in this repo — pending upload). | Student (per master doc) |
| D-002 | 2026-12-06 | Fresh GitHub repo will be created for this reworked project rather than reusing an existing one. | Student confirmed no existing repo for this phase. | Student |
| D-003 | 2026-12-06 | Claude (chat) is acting as Executor B (Linux side: schema, adapters, analysis, corpus manifests) and as Advisor (recording), building deliverables in its own sandbox. Windows lab tasks (P0-2, Phase T) are written as scripts for the student/Executor A to run on the actual VM; Claude cannot execute these itself. | No Windows VM available to Claude; network/compute constraints of the chat environment. | Pending student confirmation |

| D-004 | 2026-12-07 | Windows lab VM built with VirtualBox (NK already had it installed) rather than a different hypervisor. Windows image choice, RAM/disk/network specifics, and the evaluation ISO used are TODO — to be filled into `docs/LAB_ENVIRONMENT.md` once NK has actually built the VM. | Matches what NK already had available; Rs 0 cost target satisfied by using a free Microsoft evaluation image rather than a licensed one. | Student |

## Open questions pending student/advisor input

- Mimikatz `event::clear` — institution policy not yet confirmed (P0-5).
- Which Windows evaluation image (10 Enterprise, 11 Enterprise, Server 2022/2025) -- see `docs/LAB_ENVIRONMENT.md` Section 1. Log as D-005 once decided.
- Repo is now created, public, and pushed (`https://github.com/niketkrishnan/EVTX-ANTIFORENSIC`) -- this line is now resolved, kept here for history.

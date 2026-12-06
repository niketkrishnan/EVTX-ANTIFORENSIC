# Decisions

Format: `D-nnn | date | decision | rationale | who approved`

| ID | Date | Decision | Rationale | Approved by |
| --- | --- | --- | --- | --- |
| D-001 | 2026-12-06 | Project reworked from "Same Log, Different Answers" (parser divergence) to "Erased but not gone" (anti-forensic recoverability). Old TASKLOG/EVIDENCE/DECISIONS from the prior framing are NOT carried forward into this repo. | Literature check found parser-divergence findings already documented (NCC Group 2019; EvtxECmd/Rust-evtx changelogs). See master doc Section 2–3 and `LITERATURE_CHECK_REPORT.md` (not yet in this repo — pending upload). | Student (per master doc) |
| D-002 | 2026-12-06 | Fresh GitHub repo will be created for this reworked project rather than reusing an existing one. | Student confirmed no existing repo for this phase. | Student |
| D-003 | 2026-12-06 | Claude (chat) is acting as Executor B (Linux side: schema, adapters, analysis, corpus manifests) and as Advisor (recording), building deliverables in its own sandbox. Windows lab tasks (P0-2, Phase T) are written as scripts for the student/Executor A to run on the actual VM; Claude cannot execute these itself. | No Windows VM available to Claude; network/compute constraints of the chat environment. | Pending student confirmation |

## Open questions pending student/advisor input

- Mimikatz `event::clear` — institution policy not yet confirmed (P0-5).
- Windows lab VM (P0-2) status not yet confirmed.
- Repo not yet created on GitHub — commits are being staged locally in the sandbox until a URL is provided.

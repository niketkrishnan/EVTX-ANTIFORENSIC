# 02 — Project Execution Instructions (reworked 6 Dec 2026)

**Project:** Erased but not gone: measuring what survives real Windows Event Log anti-forensic tampering, and whether forensic tools recover it (M.Tech final project, target IEEE conference paper).
**Who reads this:** every Claude account or person who sets up or runs project work.
**Read first (in this order):** (1) the master project document (the student sends it before this file; it now describes this reworked topic), (2) this file, (3) `LITERATURE_CHECK_REPORT.md`, (4) repo `docs/CONVENTIONS.md`, `docs/DECISIONS.md`, `docs/SOURCES.md`, `docs/EVIDENCE_LOG.md`. If you do not have the master document, stop and ask the student. If this file and the master document conflict, stop and ask the advisor.

**This supersedes an earlier version of this file written for the "parser divergence" framing.** Discard any older copy; the task list below is different (anti-forensic techniques and recovery, not cross-parser comparison on undamaged/synthetically-damaged files).

---

## 1. How we work

- **Continuous, not weekly.** We do not wait for one task per week. Set up everything, then complete tasks in dependency order until the whole project is done. The 5-month timeline (about 22 weeks) is a ceiling, not a pace. Gate ceilings are in Section 9.
- **Roles.**
  - **Advisor (the Project chat):** keeps the source register, decision log and evidence log; reviews gate packets; manages repo documentation; answers "where did this come from?". Does not execute most tasks.
  - **Executor accounts (two):** run tasks. Proposed split, adjustable by the student: **Executor A** = Windows lab (environment, Tier 1 generation, anti-forensic techniques, disk/TRIM configuration experiments); **Executor B** = Linux side (recovery tool adapters, canonical schema, runner, analysis, version drift). If you cannot run something on the student's Windows VM, write the scripts and exact steps; the student runs them and returns outputs with hashes.
  - **Student:** owns the machines, commits, final decisions, Teams weekly reports (which are **not** part of this repo), and decides policy questions such as whether Mimikatz may be used.
- **Authority.** Master document = design. `DECISIONS.md` = what has been decided. Never silently change either; propose changes to the advisor.

## 2. Recording model (non-negotiable)

Nothing exists only in a chat. For every task:

1. **Claim it** before starting: add an `IN PROGRESS` row in `docs/TASKLOG.md` (task ID, account, date). Do not start a task another account has claimed.
2. **Work on a branch** named `task/<ID>-<account>`; one task per branch.
3. **Commit message:** `<ID>: <what changed> [E-nnn] [R-...] [S-nnn]` listing evidence, run and source IDs touched.
4. **Finish it** in the repo: code, configs, manifests, raw outputs (hashed), and:
   - a `docs/TASKLOG.md` row marked `DONE` with commit hash, summary, evidence IDs, problems found;
   - an `E-nnn` entry in `docs/EVIDENCE_LOG.md` for every result;
   - an `S-nnn` entry in `docs/SOURCES.md` for any new external information;
   - a `D-nnn` entry in `docs/DECISIONS.md` for any deviation or choice.
5. **If you cannot commit,** send the advisor chat the hand-off block (in `docs/CONVENTIONS.md`) with full content, and give the student the files to commit.
6. Weekly reports go to Teams, not into this repo. `TASKLOG.md` is the per-task record and is part of the repo.

`docs/TASKLOG.md` format:

```text
| Task ID | Account | Started | Finished | Status | Commit | Evidence IDs | Summary and problems |
```

## 3. Rules for all experiments

1. **Lab only, isolated.** Anti-forensic techniques are performed only on an isolated Windows VM with throwaway host/user names and no real data, snapshotted before each experiment. Never touch real endpoints or production logs.
2. **Legitimate tooling only.** Every technique in Section 4 Phase T uses an openly available, legitimately obtained implementation (built-in Windows tools, a standard PowerShell API, Invoke-Phant0m from its public source, Mimikatz only from its official/public release and only if institution policy permits — confirm this explicitly before using it, and record the decision in `DECISIONS.md`). Never leaked-exploit or malicious tooling.
3. **Sandbox the recovery tools.** Run parsers/recovery tools in a container or VM with CPU, memory and wall-clock limits (start at 90 s per file; record timeouts as results, never retry silently). Public corpora and tampered files are untrusted input.
4. **Pin everything.** Record tool version, release date, source, SHA-256 of the artifact, OS build, locale, time zone, disk/TRIM configuration, and exact command for every run. Never mix releases within a run.
5. **Hash everything.** SHA-256 for every input and output, including the pre-tampering and post-tampering disk image state. Originals are read-only; operate on copies/snapshots.
6. **No majority vote as truth.** Ground truth comes only from the ledger (what we know we wrote before tampering), never from what tools agree on.
7. **Root-cause every discrepancy** between the ledger and a recovery result before calling it a finding: tool limitation, genuine data loss (overwritten by disk activity), harness bug, or configuration effect (TRIM already wiped it). Classify every miss this way.
8. **Pre-register.** Commit the technique list, configuration matrix, metrics and case questions before running the main experiment. No changing metrics after seeing results. Record negative and null results (e.g., a technique that leaves nothing recoverable, or a configuration where everything is recoverable).
9. **Re-run surprises.** A surprising result (e.g., 100% or 0% recovery) is reproduced at least twice, and checked against raw disk/output, before it is logged as `verified`.
10. **Deterministic where possible.** Fixed scenario scripts, non-interactive automation, documented seeds for any random element (e.g., which events are overwritten by background noise). Log anything inherently nondeterministic (real disk/TRIM behaviour is not fully deterministic — document variance across repeats).
11. **No raw corpora in Git.** Commit manifests (name, size, SHA-256, URL, licence) for third-party corpora. Commit your own tampered-disk images or raw captures only as hashes plus a description, not the files themselves, unless they are small and clearly safe to publish (no real data).
12. **Failures are data.** If an old tool version cannot be installed or run, or a technique cannot be reproduced, document how you tried and why it failed. Do not silently drop it.
13. **Honest status.** Label results `preliminary`, `verified` or `frozen`. The paper uses only `verified` or `frozen`.

## 4. Task list

Format: ID, task, depends on, output, done when. Paths are relative to the repo root. Detailed design is in the master document; Section numbers refer to it.

### Phase 0 — Setup

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| P0-1 | Initialise/update repo from the skeleton; add `docs/TASKLOG.md`; branch/commit conventions; export the reworked master document to `docs/DESIGN.md`; copy `LITERATURE_CHECK_REPORT.md` into `docs/lit/` | none | Repo structure | Skeleton committed; TASKLOG exists; DESIGN.md reflects the reworked topic |
| P0-2 | Windows lab VM with snapshotting: Windows 10/11 or Server evaluation/licensed image; isolated network; auditing on (logon, process creation with command-line logging, account management, service install, scheduled task); record build, edition, locale, time zone | none | `docs/LAB_ENVIRONMENT.md` | Build recorded with a command output; a snapshot can be taken and restored reliably; audit settings verified by generating a test event |
| P0-3 | Linux analysis environment: Python venv and Rust toolchain; Dockerfile for the Linux side; lockfiles | none | `env/`, `Dockerfile`, lockfiles | Fresh clone builds and runs a hello-world parse in a container |
| P0-4 | Recovery tool matrix: install current and at least one older release each of EvtxECmd/evtx library (pre/post 2026.10.0), Rust evtx/evtx_dump (pre/post PR #330), libevtx; check Velociraptor carve_evtx PR status and install if merged | P0-2, P0-3 | `docs/TOOLS.md` | Each row: version, date, source, SHA-256, install method, run command, independence notes |
| P0-5 | Confirm technique availability and policy: test that `wevtutil cl`, the PowerShell `ClearLog` API, and Invoke-Phant0m run on the lab VM; get explicit confirmation (student/advisor) on whether Mimikatz `event::clear` may be used under institution policy | P0-2 | `docs/TECHNIQUES.md`, `D-nnn` entry | Each technique's availability and (if applicable) policy status recorded; a fallback set agreed if Mimikatz is excluded |
| P0-6 | Corpus manifests (parser-baseline only): EVTX-ATTACK-SAMPLES, Nextron evtx-baseline, damaged samples from the Rust evtx test set. Verify licences from each repo's LICENSE at a commit | P0-3 | `data/manifests/*.csv`, `docs/CORPORA.md` | Every file has a manifest row; licence and commit recorded |
| P0-7 | Recreate the parser-baseline pilot with a robust, header/content-aware normaliser (fixes the earlier control-character failures) | P0-3, P0-4, P0-6 | `src/pilot/`, entry in `docs/EVIDENCE_LOG.md` | Reproduces or corrects the 5 Dec pilot numbers; scripts committed |
| **G0** | Gate packet to advisor (Section 8) | P0-1 to P0-7 | `docs/gates/G0.md` | Advisor review recorded in DECISIONS |

### Phase T — Tier 1 ground truth and anti-forensic techniques

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| T-1 | Ledger design and generator: scenario scripts that write marker/background events via `eventcreate` or real actions, with the ledger recording exact pre-tampering content (scenario ID, run ID, event list, timestamps, marker values) | G0 | `src/generator/`, `data/ledger/` | Running a scenario produces events and a ledger entry with no manual steps |
| T-2 | Snapshot-and-restore workflow: verified process to return the VM to a clean pre-tampering state between runs | P0-2 | `docs/SNAPSHOT_WORKFLOW.md` | Demonstrated at least 3 times with identical starting state (hash-checked where feasible) |
| T-3 | Technique scripts, M=0 (no post-tampering activity): for each confirmed technique (Section P0-5), automate: snapshot → generate ledgered events → apply technique → image/export the resulting log and disk region → restore snapshot | T-1, T-2 | `src/techniques/` | Each technique runs end-to-end at least 3 times; raw disk/log captures hashed and manifested |
| T-4 | Vary M (events written after tampering): repeat T-3 with increasing counts of post-tampering events to test the recoverable-fraction-vs-M relationship (master doc Section 5.1) | T-3 | Manifests, evidence entries | At least 3 M-levels per technique, each repeated at least 3 times |
| **G1** | Gate packet: Tier 1 techniques reproduce and are ledgered | T-1 to T-4 | `docs/gates/G1.md` | Advisor review recorded |

### Phase R — Recovery schema, adapters, harness

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| A-1 | Canonical record/recovery schema (master doc Section 5.4): header vs content fields, plus recovery status (live/recovered-from-slack/recovered-from-unallocated/recovered-from-VSS/missed) | G0 | `data/schema/record.schema.json`, `docs/SCHEMA.md` | Schema validates sample outputs |
| A-2 | One adapter per recovery tool, emitting the schema and classifying each ledgered record's status against the ledger | A-1, P0-4 | `src/adapters/` | Each adapter passes unit tests on Tier 1 clean (untampered control) files |
| A-3 | Runner harness: pinned versions, timeouts, resource limits, logging of status/crash/hang, run IDs | A-2, P0-3 | `src/runner/` | One command runs a tool set over a manifest and writes results with run ID and environment record |
| A-4 | Adapter/recovery validation: run each tool against the Phase T captures and compute recoverable fraction vs the ledger | A-2 to A-3, T-3 | `docs/EVIDENCE_LOG.md` entries | Every miss or false-recovery is root-caused (Rule 7) |
| **G2** | Gate packet | A-1 to A-4, G1 | `docs/gates/G2.md` | Advisor review recorded |

### Phase C — Real configuration matrix (disk/TRIM/time)

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| CF-1 | Define the configuration matrix: disk type (virtual with TRIM pass-through tested, and physical SSD if available) x TRIM on/off x elapsed time/disk activity level, applied to the priority techniques (`wevtutil cl`, PowerShell API) | G1 | `docs/CONFIG_MATRIX.md` | Matrix frozen before running; TRIM pass-through behaviour on the virtual disk independently verified against known TRIM literature |
| CF-2 | Run the priority techniques across the full matrix | CF-1, A-4 | Evidence entries | Each cell repeated at least 3 times; outcome recorded either way (including "fully recoverable" or "nothing recoverable") |
| CF-3 | If a physical SSD is unavailable, document this as a limitation and justify why the virtual-disk results are still informative (or are only suggestive) | CF-2 | `docs/LIMITATIONS.md` entry | Advisor has reviewed and accepted the framing |
| CF-4 | Volume Shadow Copy analysis: whether VSS is enabled/available on the lab VM, and if so, whether pre-clear event-log evidence survives in a VSS snapshot taken before each priority technique's clear event, across the same elapsed-time variants as CF-1's matrix | CF-1 | `docs/VSS_ANALYSIS.md`, evidence entries | Each cell repeated at least 3 times, same as CF-2; outcome recorded either way, including "VSS unavailable/disabled on this VM" if that is what's found |
| CF-5 | Other-artifact survey (Prefetch, USN journal, registry -- `DESIGN.md`'s own RQ2 scope): a lighter-weight pass checking whether any of these artifacts incidentally retain evidence of a clear technique's execution (not full forensic analysis of each artifact type -- a scoped check, documented as such) | CF-1 | `docs/OTHER_ARTIFACTS.md` | Each priority technique checked at least once; found evidence or documented absence either way |

### Phase V — Version drift

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| V-1 | Run old and current releases of each recovery tool (EvtxECmd/evtx pre/post 2026.10.0; Rust evtx pre/post PR #330) on a fixed set of Phase T/C captures | P0-4, A-3 | Raw outputs, run IDs | Each version has results or a documented failure |
| V-2 | Per-capture deltas between versions (recovery status changes); classify each as fix, regression or unknown, using release notes/issues/commits as evidence | V-1 | `docs/DRIFT.md`, evidence entries | Every delta class has evidence for its classification or is marked unknown |

### Phase F — Freeze and full run

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| F-1 | Freeze: technique list, configuration matrix, metric definitions (master doc Section 5.5), case questions with answer keys (Section 5.6), analysis plan (Section 5.7) | G2, CF-2, V-2 | `experiments/FROZEN.md` | Committed and tagged |
| F-2 | Full experiment run under the frozen configuration, with repeats | F-1 | `experiments/<name>/`, run IDs | All runs complete; integrity check (hashes match, no missing files) passes |
| **G3** | Gate packet | F-2 | `docs/gates/G3.md` | Advisor review recorded |

### Phase Q — Consequence and checker

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| Q-1 | Case-question evaluation: for each frozen question, whether each tool's recovered output gives the correct ledgered answer, per technique/configuration | F-2 | Evidence entries | Answer matrix complete |
| Q-2 | Build the checker (master doc Section 5.8): given a file/region and a logged clear event, flag records predating it that still appear, output Consistent / Pre-clear evidence found / Unresolved disagreement; no majority vote | A-3 | `src/checker/` | Unit-tested; documented usage |
| Q-3 | Evaluate the checker: false-warning rate on untampered control files, coverage, abstention rate, consequence accuracy with and without it | Q-1, Q-2 | Evidence entries | Metrics computed under the frozen plan |

### Phase S — Analysis and disclosure

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| S-1 | Statistics per the plan: unit is the run/scenario; paired comparisons; bootstrap confidence intervals; per-technique/per-configuration reporting | F-2, Q-3 | `analysis/`, results CSVs | Scripts regenerate every number from raw outputs |
| S-2 | Figures and tables generated by script | S-1 | `analysis/figures/` | One command regenerates all |
| S-3 | Error analysis; confirm any genuine tool gap (e.g., silently missing recoverable evidence) with a minimal reproducing case; draft a disclosure note (do not send without the student's approval) | S-1 | `docs/DISCLOSURE.md` | Each claimed gap has a minimal reproducer and evidence |
| **G4** | Gate packet: core results complete (RQ1 to RQ6) | S-1 to S-3, Q-3 | `docs/gates/G4.md` | Advisor review recorded |

### Phase X — Release

| ID | Task | Depends | Output | Done when |
| --- | --- | --- | --- | --- |
| X-1 | Results package for the paper: tables (CSV) and figures with provenance (run IDs, evidence IDs) | G4 | `results/` | Every number in the paper's tables traces to a run and an evidence entry |
| X-2 | Reproducibility package: container, lockfiles, one-command reproduce script (for the parts that do not require the isolated VM), README with exact steps, expected outputs | G4 | `scripts/reproduce.sh`, README | Fresh-clone test reproduces the analysis from stored raw outputs |
| X-3 | Final audit: SOURCES complete, EVIDENCE complete, DECISIONS complete, licences correct, no raw corpora/disk images/secrets in Git, hashes valid | X-1, X-2 | `docs/gates/G5.md` | Advisor audit recorded |
| X-4 | Release tag for submission; repository licence chosen (D-OPEN-1) | X-3 | Tag `v1.0-submission` | Tag created; paper and repo cross-referenced |

(The paper itself is written separately in Overleaf, section by section. This file covers everything the paper rests on.)

## 5. Dependencies in brief

P0 → G0 → (T phase → G1) and (A phase → G2) → CF phase and V phase → F-1 → F-2 → G3 → Q phase → S phase → G4 → X phase. Tasks with no dependency between them may run in parallel across the two executor accounts. Claim before starting to avoid collisions.

## 6. If something breaks or surprises you

Stop, record it in `TASKLOG.md` and `EVIDENCE_LOG.md` (with raw output), root-cause it (Rule 7), and tell the advisor. Do not work around it by changing the design, dropping a technique, or relaxing a metric without a `D-nnn` entry approved by the advisor.

## 7. Escalate to the advisor immediately when

- A result contradicts the Arctic Wolf mechanism or any other stated assumption in the master document.
- A technique, tool or Windows build is unavailable, blocked by policy, or has a licence problem.
- You suspect your harness rather than the tool or the technique.
- You find a likely near-duplicate prior work (the literature track reports to the advisor too).
- A change to scope, metrics, techniques or timeline seems needed.
- Mimikatz or another technique raises an institutional policy question.

## 8. Gate packet (what to send at each gate)

```text
Gate:
Tasks completed (IDs, commits):
Evidence entries (E-ids) and their status (preliminary/verified/frozen):
Sources added (S-ids):
Deviations from design (D-ids):
Known problems and open questions:
Risks to the timeline:
Ready to proceed? (yes / yes with conditions / no)
```

The advisor reviews against this file and the master document, records the outcome in `DECISIONS.md`, and either approves the next phase or lists what to fix.

## 9. Timeline ceilings (from the 5-month plan)

| Gate | Latest completion (project week) |
| --- | --- |
| G0 setup | 2 |
| G1 Tier 1 techniques reproduce | 6 |
| G2 recovery schema/adapters | 8 |
| G3 full experiments frozen and run | 13 |
| G4 core results (RQ1 to RQ6) | 16 |
| G5 audit and release ready | 20 |
| Buffer | 21 to 22 |

Work faster where possible; never trade correctness for speed. If a ceiling will be missed, tell the advisor early. Cut order if behind: second Windows build/edition, Velociraptor comparison, checker depth. Never cut the real configuration matrix (Phase C) or version drift (Phase V) — these are what distinguish this project from the Arctic Wolf case studies.

## 10. Definition of done for the whole project

All tasks and gates complete; every number in the paper's tables traces to a run, an evidence entry and raw outputs; `SOURCES.md`, `DECISIONS.md`, `EVIDENCE_LOG.md` and `TASKLOG.md` are current; the repository contains no raw third-party corpora, disk images, secrets or weekly reports; the submission tag exists.

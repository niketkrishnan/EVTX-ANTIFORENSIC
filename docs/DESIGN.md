# Erased but not gone: measuring what survives real Windows Event Log anti-forensic tampering

*Master project document (reworked 6 Dec 2026; title corrected 8 Dec 2026 -- the H1 above still read the old "Same Log, Different Answers / Parser Divergence" title from before the 6 Dec rework, see `docs/lit/CLAIMS_TO_VERIFY.md`). Status date: 6 Dec 2026. This revision replaces the earlier parser-divergence framing with an anti-forensic recoverability study after a full literature check (Section 3).*

---

## 0. Copy-paste context block for a new chat

```text
I am doing a 5-month (about 22-week) M.Tech cybersecurity final project that must become an IEEE conference paper submission (acceptance is never guaranteed; never promise it).

TOPIC (LOCKED, reworked 6 Dec 2026)
"Erased but not gone: measuring what survives real Windows Event Log anti-forensic tampering, and whether forensic tools recover it"

CORE IDEA
In an isolated Windows VM, perform real anti-forensic techniques against Windows Event Logs (wevtutil cl, Clear-EventLog / the .NET ClearLog API, Mimikatz event::clear, Invoke-Phant0m event-log-thread killing) against logs whose prior contents are known from an independent ground-truth ledger. Measure how much evidence survives (in slack space of the cleared EVTX file, in unallocated disk space, in Volume Shadow Copies, in other artifacts such as Prefetch/USN), whether forensic tools (EvtxECmd, the Rust evtx/evtx_dump carve and recover-records modes, libevtx, Velociraptor) recover it, and how recovery depends on real configuration: disk type and TRIM state, time elapsed and disk activity since the tampering, and tool version. Build a small checker that flags event-log records that predate a logged clear event and abstains when tools disagree, instead of silently trusting one tool's output.

MY RECURRING PROBLEM TO AVOID
My past projects had weak evaluations (synthetic-only benchmarks, no real datasets/configurations, no real disk behaviour). This project grounds every claim in one of three tiers: lab ground truth, real public EVTX corpora (for parser baseline behaviour only), and real tampering performed on real Windows/disk configurations.

DROPPED: AI/LLM components (crowded space; HunterAgent and others already do AI-based reconstruction under anti-forensics), and any claim resting only on the earlier "parser divergence" framing.

RULES FOR YOU
- Stay inside this scope; help me with the next concrete milestone.
- Verify facts from primary sources; label each statement as verified fact, proposal, assumption, or untested hypothesis.
- Never fabricate results, licences, versions, conference deadlines or acceptance odds.
- Do not claim novelty beyond Section 3. Never claim "first to show cleared logs retain records" or "first tool disagreement report" -- both are documented (Arctic Wolf 2026; NCC Group 2019; vendor changelogs).
- Ground truth never comes from majority vote among tools.
- Use only openly available, legitimate anti-forensic techniques in an isolated VM; never leaked-exploit or malicious tooling.
- Lab tampering is performed only on logs we generated; originals (pre-tampering disk images) are preserved read-only.
- Keep answers concise. The paper will be written in LaTeX (IEEE template), generated section by section so I can compile as I go.
```

## 1. Project at a glance

- **Title:** Erased but not gone: measuring what survives real Windows Event Log anti-forensic tampering, and whether forensic tools recover it
- **One sentence:** Perform real log-clearing and anti-forensic techniques against logs with known ground truth on real Windows/disk configurations; measure how much evidence survives and whether forensic tools recover it; and build a checker that flags pre-tampering records and abstains on disagreement.
- **Goal:** one IEEE conference paper plus a reproducible artifact (scripts, manifests, results).
- **Constraints:** cost target Rs 0 (free/open-source tools); Windows VM available (confirmed by the student); 5 months (about 22 weeks: 20 working weeks plus a 2-week buffer); one student; no human-subject study.
- **Why this satisfies the "real evaluation" requirement:** Tier 1 gives controlled ground truth; Tier 2 (real public EVTX corpora) supports only parser-baseline claims; Tier 3 uses *real* anti-forensic techniques, real Windows configurations and, where available, real disk hardware (TRIM on/off, physical SSD). No claim is allowed to rest on a tier that cannot support it (Section 5.2).

## 2. How the topic was chosen and reworked (decision record)

**Original candidates considered (unchanged from the first pass):** OAuth/API forensic auditability (tautological finding); AI-assisted forensic triage / prompt injection (crowded, needs paid APIs); federated-learning IoT botnet detection (crowded: ORNL TinyML on N-BaIoT, FL-IDS on Raspberry Pi with CIC-IoT2023, a 2026 multi-dataset evaluation; practical blockers with N-BaIoT's pre-computed features and ESP32 RAM); firmware SBOM accuracy with OpenWrt manifests (viable fallback; UniBOM and an INL study exist); Sigma-rule coverage on labelled attack EVTX (common tool-comparison pattern).

**First pivot (5 Dec 2026):** from the original "EVTX Parser Divergence" blueprint to "Same Log, Different Answers" -- a three-tier parser-comparison study (lab ground truth, real public corpora, natural conditions such as wevtutil export and dirty logs) with parser version as a factor.

**Second pivot (6 Dec 2026, this revision):** the student judged the parser-divergence framing too theoretical for a strong DFIR+VAPT project, and asked for a full literature check before reworking. That check found:

- Header/content timestamp and record-ID divergence, and version-to-version differences in record counts, are already documented (NCC Group 2019; EvtxECmd and Rust-evtx changelogs/PRs). The parser-divergence framing risked restating known findings.
- A closely adjacent, more concrete and VAPT-flavoured problem is largely open: how much evidence survives *real* attacker log-tampering techniques, under *real* disk/OS conditions, and whether forensic tools recover it. An incident-response firm (Arctic Wolf) published a qualitative finding on exactly this on 19 Nov 2026, recommending that tools flag surviving pre-clear records -- but reported no systematic measurement across techniques, configurations or tool versions.
- This reframing keeps almost all of the original machinery (ground-truth ledger, canonical schema, parser adapters, version-drift runs, the checker) and redirects the "damage" source from synthetic mutation to real anti-forensic techniques, directly answering the recurring weak-evaluation problem.

Full search log, sources and novelty table: see `LITERATURE_CHECK_REPORT.md` (6 Dec 2026) and the repository's `docs/SOURCES.md` / `docs/lit/`.

## 3. Novelty position (what is known, what is open)

> LIT-3 note (9 Dec 2026): no verdict change. Schuster 2007 (S-007) already names unallocated clusters and file slack as recovery sources, so credit it with that point; and word the checker's measured rates as test-set results, not technique error rates (S-041, S-065). Details in `docs/lit/NOVELTY_ASSESSMENT.md`.

**Verified prior art:**

- **Arctic Wolf (Pixley, Draeger), "Windows Event Log Cleared? Think Outside the Box", 19 Nov 2026 (read in full):** clearing a log truncates the file after the first 64 KB cluster and resets record numbers; the remainder of that first cluster still holds old records. Two real incidents: one with 104 recoverable records in slack space (corroborated across Event Viewer, EvtxECmd and Magnet AXIOM), one with 43 of 44 records in unallocated space after repeated PowerShell clears. The authors report that, to their knowledge, no forensic tool they tested flags such slack records as pre-clear, and recommend that tools add this.
- **NCC Group, 2019:** wevtutil/Event Viewer export rewrites header timestamps and renumbers header record IDs; tested on old tool versions (python-evtx 0.6.1, Plaso 20190531, libevtx 20181227).
- **EvtxECmd / evtx library 2026.10.0 (read in full):** new parser; record counts match the Rust evtx parser over 1,039 logs, about 331,000 more records than before; damaged chunks/records are logged and skipped; records hidden in another record's slack (DanderSpritz eventlogedit) are returned with a HiddenRecord flag.
- **Rust evtx PR #330, merged 30 Oct 2026 (read in full):** a corrupt record header used to end a chunk and lose later live records; the fix recovers 175 more records across three test samples; libevtx (20260705) still stops at the bad record.
- **A Velociraptor carve\_evtx plugin was proposed (PR opened Oct 2026)** to scan raw disk/unallocated space/pagefile/memory for EVTX chunks; it does not yet recover old records from live chunk slack (merge status unverified).
- **Academic EVTX recovery work exists but does not match our design:** Shin/Cheon/Kim (J. KIISC 2016) propose recovery algorithms for deleted/damaged EVTX with experimental success rates; a 2017 ICDF2C paper proposes an EVTX carving algorithm; Schuster (DFRWS 2007) covers format and raw-image carving. None performs a ground-truthed, cross-tool, cross-configuration measurement of real anti-forensic tampering.
- **SSD/TRIM and disk-usage literature (not EVTX-specific)** shows recoverability depends strongly on TRIM state, disk type, time since deletion and disk activity -- a validity threat our design must control for, not an EVTX finding.
- **Forensic tool validation methodology (NIST CFTT, and academic critiques of it)** establishes the accuracy/repeatability/reproducibility/error-rate framework our statistics should follow, and shows that ad hoc or one-off validations (like the original AutoDFBench mischaracterisation) are a known weakness to avoid; AutoDFBench 1.0 itself is a NIST-CFTT-based benchmarking framework, not EVTX prior art.

**Cannot be claimed:** "cleared/tampered logs can retain recoverable evidence" (documented since 2007, and in the 2026 Arctic Wolf case studies); "forensic tools disagree on damaged files" (documented in changelogs/trackers); "wevtutil export skews header timestamps" (NCC 2019).

**Appears open (based on this literature check, which used general web search only -- NOT a systematic database review):** a reproducible, ground-truthed, cross-technique, cross-configuration (disk/TRIM, time elapsed, tool version) measurement of how much evidence survives real Windows Event Log anti-forensic tampering, whether current forensic tools recover it, and a checker that flags pre-tampering records and abstains on disagreement.

**Biggest risk is timing, not absence of the gap.** The area moved fast in the two months before this check (Arctic Wolf's finding, the Velociraptor carving PR, and two tool-version changes). A vendor could ship the "flag pre-clear records" feature before we finish; monitor this monthly (Section 7).

**Literature TODO (Weeks 1-2, with supervisor -- the general web search above is not a substitute):** search IEEE Xplore, ACM DL, ScienceDirect (FSI:DI), SpringerLink, dblp, Google Scholar for: `EVTX recovery anti-forensic`, `Windows event log clearing recoverable evidence`, `EVTX file carving`, `Windows event log tampering detection`, `SSD TRIM forensic tool evaluation`, `forensic tool validation event logs`, plus snowballing from the Arctic Wolf write-up, Shin et al. 2016, and the ICDF2C 2017 carving paper. Record results in a novelty table (`docs/lit/NOVELTY_ASSESSMENT.md`).

## 4. Research questions

None assumes evidence always survives or is always recovered; both directions are valid reportable results.

- **RQ1 (mechanism and extent):** How much pre-tampering event-log evidence survives each anti-forensic technique (wevtutil cl, Clear-EventLog/API, Mimikatz event::clear, Invoke-Phant0m), measured against an independent ground-truth ledger?
- **RQ2 (where it survives):** Where does surviving evidence live -- first-cluster slack inside the live EVTX file, unallocated disk space, Volume Shadow Copies, or other artifacts (Prefetch, USN journal, registry) -- and how does this differ by technique?
- **RQ3 (configuration sensitivity):** How does recoverability depend on real configuration: disk type and TRIM state, elapsed time and disk/log activity since tampering, and Windows build?
- **RQ4 (tool recovery):** Do current forensic tools and tool versions (EvtxECmd, Rust evtx/evtx\_dump carve and recover-records modes, libevtx, Velociraptor if its carving plugin lands) recover the surviving evidence, and do they flag it as pre-tampering?
- **RQ5 (version drift):** Does recovery behaviour change across tool releases (old vs current), and are changes fixes or regressions?
- **RQ6 (consequence):** Does recovered (or missed) evidence change the answer to fixed investigation questions (e.g., did event E happen before the clear; what did the attacker do before log clearing)?
- **RQ7 (mitigation):** Can a small checker that flags records predating a logged clear event, and abstains when tools disagree, reduce wrong or unsupported conclusions, and at what cost in false warnings?

## 5. Evaluation design

### 5.1 Tiers, data and oracles

| Tier | Data | Oracle | Supports claims about |
| --- | --- | --- | --- |
| 1 Lab ground truth | Isolated Windows VM; real actions plus custom marker events via `eventcreate`; then real anti-forensic techniques applied to the log | Own ground-truth ledger (what existed before tampering) | Recoverability (RQ1-RQ3), tool recovery (RQ4), consequence (RQ6), checker cost (RQ7) |
| 2 Real public EVTX corpora | EVTX-ATTACK-SAMPLES; Nextron evtx-baseline; damaged samples from the evtx repo test set | None (differential only) | Parser-baseline behaviour only (how tools parse ordinary and already-damaged files); NOT used for recoverability claims, since these corpora are not tampering experiments |
| 3 Real configuration variation | Same VM: disk type (physical SSD if available, else virtual disk with TRIM pass-through tested), TRIM on/off, elapsed time and disk activity after tampering, Windows build/edition if a second is available | Original pre-tampering ledger and disk image | Configuration sensitivity (RQ3), reproducibility of the Arctic Wolf findings under our own conditions |

**Tier 1 / anti-forensic techniques (each on a fresh VM snapshot, each repeated at least 3 times):**

1. `wevtutil cl <log>` (standard clear).
2. PowerShell `[System.Diagnostics.Eventing.Reader.EventLogSession]::GlobalSession.ClearLog(...)` (the API Arctic Wolf observed attackers using directly).
3. Mimikatz `event::clear` (only if a legitimately obtained, unmodified build is used in the isolated VM; document provenance).
4. Invoke-Phant0m (suspends/kills Event Log service threads so events are never written, rather than clearing existing ones) -- a different mechanism, included for contrast.
5. A no-tampering control log, generated and left alone, to calibrate baseline parser agreement (reuses the original parser-comparison pilot's logic).

For each technique: generate N marker/background events (ledger records exact content, timestamps, record IDs), perform the technique, then generate M more events to simulate continued system use before acquisition. Vary M (0, few, many) to test how much new activity overwrites the slack evidence -- this is the "recoverable fraction vs. events written since tampering" model from the literature check (Section 4 of `LITERATURE_CHECK_REPORT.md`).

**Ledger (JSON/JSONL, separate from parser/recovery tool output):** scenario ID, run ID, technique, exact pre-tampering event list (IDs, timestamps, markers), M (post-tampering event count), disk/TRIM configuration, OS build, locale, time zone, disk image hash before and after tampering, tool versions and hashes used for recovery. **Ground truth never comes from tool majority vote.**

**Tier 2 details (parser-baseline only, carried over from the earlier pilot):** EVTX-ATTACK-SAMPLES (GPL-3.0 per listing, \~278 files, re-verify), Nextron evtx-baseline (Apache-2.0 per listing, re-verify), damaged samples from the Rust evtx test set (e.g. `sample_with_a_bad_chunk_magic.evtx`, `sample-with-zero-data-size-event.evtx`). These establish that our adapters parse ordinary and pre-existing-damage files correctly before we trust them on our own tampering experiments; they do not support any recoverability claim.

**Tier 3 configuration matrix:** disk type x TRIM state x elapsed/activity level, applied to a subset of Tier 1 techniques (prioritise `wevtutil cl` and the PowerShell API, since those are best documented in the literature). If no physical SSD is available, state this as a limitation and rely on virtual-disk TRIM pass-through, checked against known TRIM behaviour literature.

### 5.2 Claim matrix (what each tier may support)

- "X% of pre-clear events were recoverable under technique T" requires Tier 1 (known ground truth).
- "Recoverability depends on disk/TRIM/time" requires Tier 3.
- "Tool X parses ordinary/already-damaged files correctly" is Tier 2 only; never extended to a recoverability claim.
- "Tool X recovers/misses/flags surviving evidence" requires Tier 1 (or Tier 3) with the ledger as oracle.
- "Results changed between tool releases" works wherever the same files are run through multiple versions.
- Checker false-warning rate is measured on Tier 1 untampered (control) files only.

### 5.3 Tools and versions

| Candidate | Role | Notes |
| --- | --- | --- |
| EvtxECmd / evtx library | primary recovery tool (C#) | compare pre- and post-2026.10.0; needs Windows or .NET; has a HiddenRecord flag for a different slack case (DanderSpritz) -- check whether it also surfaces post-clear slack records |
| Rust `evtx` / `evtx_dump` | cross-platform, `--carve` and `--recover-records` modes | compare pre- and post- PR #330 (30 Oct 2026); carve mode scans raw input for chunks |
| libevtx (`pyevtx`, `evtxexport`) | C, comparison baseline | documented (PR #330) to stop at the first unreadable record in a chunk |
| Velociraptor `carve_evtx` | optional, if the Oct 2026 PR has merged | check merge status before relying on it; as of the PR, does not yet recover in-chunk slack |
| Get-WinEvent / Windows Event Viewer | native reference, never sole oracle | used by Arctic Wolf to corroborate manual findings |
| X-Ways / manual hex review | manual ground-truth cross-check for a subset of files | used by Arctic Wolf; optional given tool access |

**Independence rule:** check source/dependencies before treating two tools as independent (Plaso wraps libevtx; verify, do not assume). Pin every version and hash. Never mix releases inside one run.

**Version-drift design:** for EvtxECmd/evtx and Rust evtx, run both an older release and the current one (spanning the 2026.10.0 and PR #330 changes respectively) over identical tampered files; classify differences as fix, regression or unknown using changelogs/PRs as evidence.

### 5.4 Canonical schema

Per-record: header-level fields (header record ID, header timestamp) and content-level fields (EventRecordID, SystemTime, Event ID, provider, channel, computer, SID, ordered EventData) kept separate (the header/content distinction from the earlier pilot remains useful for explaining *why* a record is or is not recognised as pre-clear). Per-record recovery status: live, recovered-from-slack, recovered-from-unallocated, recovered-from-VSS, missed. Parser status, warnings, errors, source SHA-256, tool version, options used. Control characters and encoding handled by a robust normaliser (the original pilot's three normaliser failures must not recur).

### 5.5 Metrics

Recoverable fraction (recovered pre-clear records / ground-truth pre-clear records), by technique and configuration; false-recovery rate (claimed recovery that does not match the ledger); silent-miss rate (evidence present on disk but not surfaced by the tool, no warning); explicit-failure/warning rate; version-delta rate; consequence accuracy (does recovered evidence yield the correct answer to a fixed investigation question); checker false-warning rate, coverage, and abstention rate (measured on Tier 1 control files).

### 5.6 Case questions (fixed and frozen before running)

Examples: did marker event E happen before the logged clear; how many logons occurred before tampering; what was the last command-line/process-creation event before the attacker cleared the log. Each has a deterministic answer from the ledger.

### 5.7 Statistics

Unit of analysis is the run/scenario. Paired comparisons (technique vs technique; configuration vs configuration; old vs new tool version). Bootstrap confidence intervals; appropriate paired tests for binary outcomes. Report per tier/technique separately. Freeze metric definitions, case questions and the technique/configuration matrix (commit hash) before the main run. Negative/null results (e.g., a technique that leaves nothing recoverable) are reported.

### 5.8 The checker (RQ7)

A small CLI: given an EVTX file (or disk image region) and a logged clear-event record, scan for records whose record ID or marker predates that clear event but still appear in the file/slack/unallocated space; output **Consistent** (no pre-clear remnants found or all are already flagged by the input tool), **Pre-clear evidence found** (with file hash, record IDs, and which tool found them), or **Unresolved disagreement** (tools disagree on what remains; abstain, keep every tool's raw output and version). Never claims recovered content proves attacker intent beyond what the ledger supports; never uses tool majority vote as truth. Evaluate false-warning rate on untampered control files, and consequence accuracy with and without the checker.

## 6. Earlier pilot results (preliminary, 5 Dec 2026; parser-baseline framing, still relevant)

A throwaway script compared three parsers on EVTX-ATTACK-SAMPLES (277 of 278 files), using python-evtx 0.8.1, the Rust `evtx` Python bindings 0.15.0, and libevtx 20260705 (`pyevtx`). Record counts were identical across the three (8,255), but header record ID differed from the content EventRecordID in 270 of 277 files (python-evtx reports the content ID; Rust and libevtx report the header ID), and header timestamp differed from content SystemTime by more than 1 s in 2,000 of 8,255 records across 241 files. This remains useful groundwork: it validates that our adapters can tell header-level from content-level fields, which is exactly what distinguishes a live record from one sitting in cleared slack. The pilot scripts were not saved and must be recreated in Week 1, extended to classify each record's recovery status (live/recovered/missed) against a ledger rather than just comparing tools to each other.

## 7. Feasibility status and open items

**Confirmed:** EVTX-ATTACK-SAMPLES and evtx-baseline exist and are usable for parser-baseline checks; three parser implementations run on Linux; header/content field separation is meaningful and reproducible.

**To confirm in Weeks 1-2 (go/no-go):**

1. Windows VM supports auditing, command-line logging, and snapshotting (needed to repeat each technique from a clean state).
2. The techniques in Section 5.1 reproduce the Arctic Wolf mechanism (first-cluster slack retention) on the current Windows build.
3. A legitimately obtained, unmodified Mimikatz build is available if that technique is kept; if not, drop it and note the gap.
4. Disk/TRIM configuration can be controlled and verified (virtual disk TRIM pass-through, or physical SSD access).
5. EvtxECmd, Rust evtx (old and current), and libevtx all run and their carve/recover-records options work as documented.
6. Whether the Velociraptor carve\_evtx PR has merged, and if so whether it is usable.
7. Literature check with the supervisor using real database access (Section 3), since the search run so far was general web search only.

**Risks and mitigations:**

- **Timing/scoop risk:** the area is moving fast (Section 3). Mitigation: monitor EvtxECmd, Rust evtx and Velociraptor release notes monthly; if a tool ships pre-clear flagging before we finish, reframe our contribution around the cross-technique/cross-configuration measurement and checker evaluation, which remains distinct work.
- **Disk/TRIM validity threat:** a lab VM's virtual disk may not behave like a real SSD. Mitigation: use at least one physical-disk run if hardware allows, and report virtual-disk results as a stated limitation otherwise.
- **Ethics/tooling:** anti-forensic tools used must be openly available and legitimately obtained; document provenance for each; never leaked-exploit tooling.
- **Mimikatz availability/policy:** the student's institution or antivirus may block it; have a fallback technique (e.g., just wevtutil cl, the PowerShell API, and Invoke-Phant0m) ready.
- **Scope creep:** no AI/LLM component, no real endpoints, no human-subject study.

## 8. 5-month plan (about 22 weeks)

| Weeks | Work | Deliverable |
| --- | --- | --- |
| 1-2 | Literature search (real databases) and novelty table; recreate the parser-baseline pilot with a header/content-aware normaliser; verify corpora licences; set up the Windows VM with snapshotting; confirm technique availability (esp. Mimikatz) | Novelty table, go/no-go report, working baseline pilot |
| 3-4 | Ground-truth ledger design; event generator (marker events via `eventcreate`); scenario scripts for each technique on a clean snapshot | Repeatable Tier 1 generator and ledger |
| 5-6 | Run each technique (Section 5.1) at M=0 post-tampering events; first recoverability measurements; choose target venue and template | First recoverability results per technique, venue decision |
| 7-8 | Vary M (events written after tampering); build parser/recovery adapters and canonical schema around recovery status | Recoverable-fraction-vs-M dataset |
| 9-10 | Tier 3 configuration matrix: disk type, TRIM on/off, elapsed time; repeat key techniques | Configuration-sensitivity dataset |
| 11-12 | Version-drift runs (old vs current EvtxECmd/evtx, Rust evtx pre/post PR #330) over tampered files | Drift dataset |
| 13 | Freeze techniques, configurations, metrics and case questions; run the full experiment matrix | Frozen results dataset |
| 14-15 | Case-level (consequence) evaluation; build the checker | Case-answer results, working checker |
| 16 | Evaluate the checker; statistics, figures, error analysis; responsibly report any genuine tool gaps to maintainers | Figures/tables, issue reports |
| 17-18 | Draft the paper in LaTeX (IEEE template), section by section | Complete first draft |
| 19 | Supervisor review; independent re-run of key experiments; fix claims and citations | Reviewed draft |
| 20 | Revise; assemble the reproducibility package | Revised paper, artifact |
| 21-22 | Buffer; final formatting and submission prep against the venue's current call | Submission-ready manuscript |

**Go/no-go checkpoints:** end of Week 2 (VM and baseline pilot work; techniques confirmed available); end of Week 6 (first recoverability results exist for at least one technique; venue chosen); end of Week 10 (configuration matrix reproducible); end of Week 15 (core results for RQ1-RQ6 complete). If behind, cut in this order: second Windows build/edition, Velociraptor carving comparison, checker depth. Never cut the real-configuration matrix (Tier 3) or version drift -- these are what distinguish this from the Arctic Wolf case studies.

## 9. Paper outline and venue

1. Introduction (problem, RQs, contributions). 2. Related work (EVTX format, log clearing and anti-forensics, forensic tool validation methodology, SSD/TRIM recoverability literature, the grey literature in Section 3). 3. Threat model and scope (attacker clears/kills logging to hide activity; defender has disk access post-incident). 4. Data and ground truth (three tiers, ledger, techniques, configurations). 5. Method (techniques, tools, versions, schema, configuration matrix, metrics, checker). 6. Results (recoverable fraction per technique, where evidence survives, configuration sensitivity, tool recovery and version drift, consequence, checker trade-offs). 7. Discussion (what an examiner/tool vendor should do; reporting practice). 8. Limitations and ethics (one Windows family/build, specific tool versions, lab-only, no human study, disclosure). 9. Conclusion.

**Venue:** not yet chosen (D-OPEN-2). Candidates to check against their current calls: IEEE forensics/security conferences such as IEEE WIFS and IEEE TrustCom; DFRWS (not IEEE, backup) is a particularly strong fit given its focus on digital forensics research. Verify each CFP, template, page limit, and review model before writing. Choose by Week 6.

## 10. Defensible contribution claims (only if the data supports them)

1. A reproducible, ground-truthed measurement of how much event-log evidence survives real anti-forensic tampering techniques, across techniques and real disk/OS configurations.
2. A mapping of *where* surviving evidence lives (chunk slack, unallocated space, VSS, other artifacts) per technique.
3. A measurement of whether current forensic tools, and old vs current releases of them, recover and/or flag this evidence.
4. A measurement of whether recovered (or missed) evidence changes the answer to fixed investigation questions.
5. A disagreement-aware, abstaining checker that flags records predating a logged clear event, with measured false-warning and coverage costs.

**Never claim:** first observation that cleared logs retain records (Arctic Wolf, 2026; carving literature since 2007); first tool-disagreement report; that offline lab tampering proves what a live attacker achieved in a specific real incident; that a tool's silence means evidence is truly gone (only that it wasn't surfaced).

## 11. Scope, ethics, licensing

**In scope:** anti-forensic techniques performed only in an isolated Windows VM against logs we generated; only openly available, legitimately obtained tooling (e.g., Sysinternals/PowerShell-native methods, and Mimikatz only if a legitimate unmodified build is used and its use is disclosed); public third-party EVTX corpora for parser-baseline checks only; offline disk-image analysis.

**Out of scope:** real endpoints, production logs, human-subject studies, other log formats, AI/LLM components, any leaked-exploit or malicious tooling, deployment of techniques outside the isolated VM.

**Licensing:** institution-provided or properly licensed Windows evaluation environment. Check each corpus licence (GPL-3.0 for EVTX-ATTACK-SAMPLES, Apache-2.0 for evtx-baseline per their listings; re-verify on the repos) before redistributing anything.

**Responsible disclosure:** if a tool is found to silently miss recoverable evidence it should reasonably flag, report this to the maintainer through their issue tracker before or alongside publication, and describe this process in the paper (this is exactly what Arctic Wolf's write-up recommended vendors do).

## 12. Sources (selected; full register in `docs/SOURCES.md`; full literature-track deliverables -- matrix, search log, novelty assessment, claims, open questions -- added 8 Dec 2026 in `docs/lit/`, start at `docs/lit/SUMMARY.md`)

- Arctic Wolf (Pixley, Draeger), "Windows Event Log Cleared? Think Outside the Box", 19 Nov 2026: https://arcticwolf.com/resources/blog/windows-event-log-cleared-think-outside-the-box/
- NCC Group, "Export corrupts Windows Event Log files", 2019: https://www.nccgroup.com/research/export-corrupts-windows-event-log-files/
- EvtxECmd / evtx library releases (2026.10.0): https://github.com/EricZimmerman/evtx/releases
- Rust evtx repository and PR #330 (resync past a corrupt record header): https://github.com/omerbenamram/evtx and https://github.com/omerbenamram/evtx/pull/330
- Velociraptor carve\_evtx PR: https://github.com/Velocidex/velociraptor/pull/5063
- Schuster, "Introducing the Microsoft Vista event log file format", DFRWS 2007: https://dfrws.org/sites/default/files/session-files/2007\_USA\_paper-introducing\_the\_microsoft\_vista\_log\_file\_format.pdf
- Shin, Cheon, Kim, "Study on Recovery Techniques for the Deleted or Damaged Event Log (EVTX) Files", J. KIISC 26(2), 2016: https://koreascience.kr/article/JAKO201615139871231.pdf
- "A Novel File Carving Algorithm for EVTX Logs", ICDF2C 2017: https://link.springer.com/10.1007/978-3-319-73697-6\_7
- MITRE ATT&CK T1070.001 (Clear Windows Event Logs): https://attack.mitre.org/techniques/T1070/001
- EVTX-ATTACK-SAMPLES: https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES
- Nextron evtx-baseline: https://github.com/NextronSystems/evtx-baseline
- SSD/TRIM recoverability literature (validity-threat background): Hadi et al., arXiv 2307.10192; AUT thesis on TRIM/garbage collection and recoverability over time
- NIST CFTT / forensic tool validation methodology background: see `docs/SOURCES.md` S-038 to S-041 (now resolved as four distinct papers, replacing the earlier single reserved placeholder)
- Full search log, novelty table and corrections: `LITERATURE_CHECK_REPORT.md` (6 Dec 2026)

## 13. Immediate next actions (start of Week 1)

1. Stand up the Windows VM with snapshotting; enable auditing (process creation with command line); record OS build, locale, time zone.
2. Confirm availability of each anti-forensic technique in Section 5.1, including whether a legitimate Mimikatz build is usable under institution policy.
3. Recreate the parser-baseline pilot with a header/content-aware normaliser (fix the control-character failures from the first pass).
4. Clone EVTX-ATTACK-SAMPLES and evtx-baseline; verify licences and counts.
5. Run the Section 3 literature searches on real databases (IEEE Xplore, ACM DL, ScienceDirect, SpringerLink, dblp) and fill the novelty table; review with the supervisor.
6. Check Velociraptor carve\_evtx PR merge status.

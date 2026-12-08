# 01 — Literature Review and Verification Instructions (reworked 6 Dec 2026)

**Project:** Erased but not gone: measuring what survives real Windows Event Log anti-forensic tampering, and whether forensic tools recover it (M.Tech final project, target IEEE conference paper, 5-month timeline).
**Who reads this:** every Claude account or person doing literature or verification work on this project.
**Read first (in this order):** (1) the master project document (the student sends it before this file — it now describes this reworked topic, not the earlier "parser divergence" one), (2) this file, (3) the repo's `docs/lit/` (if present) and `docs/SOURCES.md`, `docs/DECISIONS.md`. (4) `LITERATURE_CHECK_REPORT.md`, a first-pass literature check already done on 6 Dec 2026 — read this before searching further; it already found and read some sources, and flags which ones still need full reading. If you lack any of these, stop and ask the student. Do not work from memory of the project.

**This supersedes an earlier version of this file written for the "parser divergence" framing.** If you have an older copy, discard it; the themes, claims and search strings below are different.

---

> **Committed to the repo 8 Dec 2026 (was previously only a chat upload, never in git — any session before this date had to be re-sent this file manually).** Status as of commit: LIT-1 and LIT-2 (see `docs/TASKLOG.md`) have completed Section 9 items on Velociraptor PR #5063 (merged, resolved) and partially re-scoped the Arctic Wolf/Rust evtx conflict. The full database sweep (Section 5), snowballing (Section 5), and the four specific full-text reads this file's Section 9 originally flagged are still open — see `docs/lit/CLAIMS_TO_VERIFY.md` Section C and `docs/lit/SEARCH_LOG.md` Part B for the exact current state before starting new work here, so it is not repeated.

## 1. Your job

1. Build a complete, auditable literature base so every claim in the paper traces to a verified source — on event-log anti-forensics and recovery, forensic tool validation, and SSD/disk recoverability.
2. Decide, with evidence, whether the project's contribution is novel (Section 8), going beyond the preliminary verdict in `LITERATURE_CHECK_REPORT.md`.
3. Re-verify every claim already in that report and in `docs/SOURCES.md` that is still marked SNIPPET or UNVERIFIED (Section 9).
4. Keep an audit trail good enough that any claim can be traced in under a minute if a reviewer asks "where did this come from?".

Boundaries: you do not change the project design. If the literature says the design should change, report it (Section 13); the advisor decides.

## 2. Recording rule (non-negotiable)

Nothing exists only in a chat. After every task, either (a) commit it to the GitHub repo, or (b) send the advisor chat the full content using the hand-off block in the repo's `docs/CONVENTIONS.md`. If you cannot commit, give the student the complete file contents to commit and tell the advisor what was produced. Commit message format: `LIT-<task>: <what> [S-nnn ...]`.

## 3. Verification rules

| # | Rule |
| --- | --- |
| V1 | Never invent authors, titles, venues, years, DOIs, page numbers, quotes, statistics, version numbers or licences. If unsure, write UNVERIFIED. |
| V2 | A source is "read" only if you opened the real page or PDF and read the relevant parts. A search snippet is not reading. |
| V3 | Cite the original. If a blog cites a paper or a tool's behaviour, find the paper, the code, or the release note itself. |
| V4 | Any fact the paper's argument depends on needs the original source plus one independent confirmation, or it is labelled single-source. |
| V5 | Take bibliographic data from the publisher or DOI landing page and cross-check with DBLP or Crossref. Record the DOI, peer-reviewed vs preprint status, and check for later versions or corrections. |
| V6 | Claims about software are true for a version. Record version, release date, commit hash where available, and access date — this matters especially here, since EvtxECmd, Rust evtx and Velociraptor all changed behaviour in Oct/Nov 2026. |
| V7 | Read licences from the repository's own LICENSE file at a recorded commit, not from mirrors or listings. |
| V8 | Separate what a source says from what we conclude. Our reasoning is labelled INFERENCE. |
| V9 | Blogs, vendor write-ups (including the Arctic Wolf article this project rests on), wiki pages and issue threads are leads, not proof. A claim we rely on gets reproduced in our own lab (a task in the execution file), not just cited. |
| V10 | Record publication date and last-updated date. This area moves fast: re-check tool changelogs and vendor blogs monthly, not just once. |
| V11 | Copy numbers exactly with units, context and denominator. Recompute any derived number yourself. |
| V12 | When sources disagree, record both and say so. Never pick one silently. |
| V13 | Record searches that found nothing, with exact queries. Never write "no prior work exists". Write "not found in searches X on date Y" with the log reference. |
| V14 | Notes may contain short quotes (under 15 words) with page or section. Everything else is paraphrased in your own words. Do not paste paywalled full text into the repo. |
| V15 | No LLM output, including your own recall, is a source. Recall produces leads; leads must be verified against the real document. |

**Status labels** (use on every claim and every source): `VERIFIED`, `SNIPPET`, `SECONDHAND`, `UNVERIFIED`, `INFERENCE`.

## 4. What the literature review must cover

| Theme | Guiding questions |
| --- | --- |
| A. EVTX format internals | File header, chunk header, record header vs content fields, DIRTY/FULL flags, checksums — what does clearing actually truncate/reset, per the format documentation (libevtx) and Schuster 2007? |
| B. Log clearing and anti-forensic techniques | How do `wevtutil cl`, the .NET `ClearLog` API, Mimikatz `event::clear`, and Invoke-Phant0m each work mechanically? What does MITRE ATT&CK T1070.001 document? What do detection vendors (Elastic, Splunk, Sophos) say gets logged when a clear happens? |
| C. Evidence recovery and carving | EVTX carving algorithms (Shin et al. 2016; the 2017 ICDF2C paper); the Arctic Wolf 2026 finding and its mechanism claim; Rust evtx's `--carve`/`--recover-records` and the Velociraptor carve_evtx PR; what each tool claims to recover and from where (chunk slack vs unallocated space vs VSS). |
| D. SSD/TRIM and disk recoverability (validity-threat background, not EVTX-specific) | How do TRIM state, disk type, elapsed time, and disk activity affect what is recoverable after deletion? This bounds how strong our configuration-sensitivity claims can be. |
| E. Forensic tool testing and validation methodology | NIST CFTT approach; how error rate, repeatability and reproducibility are defined and measured; critiques of ad hoc tool validation (relevant since we are building our own validation study). |
| F. Datasets and corpora | EVTX-ATTACK-SAMPLES, evtx-baseline, Hayabusa samples — provenance, licensing, whether any already contain log-clearing scenarios we could cross-check against. |
| G. Detection of log tampering / timestamp manipulation | Academic work (DFRWS EU 2020 and similar) on detecting that logs were tampered with — related but distinct from recovering what was in them. |
| H. AI-based reconstruction under anti-forensics | HunterAgent and similar — confirms this angle is crowded; read enough to state precisely what it does NOT do (so our contribution is not duplicated and not accidentally framed as competing with an AI method). |
| I. Statistical methods | Sources for bootstrap confidence intervals, paired tests, recoverable-fraction modelling. |
| J. Venue fit | Recent DFRWS, IEEE WIFS, IEEE TrustCom papers: structure, length, evaluation expectations, review model — supports decision D-OPEN-2. DFRWS in particular publishes exactly this kind of work. |

## 5. Search protocol

**Databases (all of them, for every seed string):** IEEE Xplore, ACM Digital Library, ScienceDirect (especially Forensic Science International: Digital Investigation), SpringerLink, Google Scholar, arXiv, DFRWS proceedings (dfrws.org), dblp, Semantic Scholar. This is the step `LITERATURE_CHECK_REPORT.md` explicitly did NOT do (it used general web search only) — treat it as the first pass, not the finished review.
**Grey literature (labelled as such):** GitHub issues/PRs/releases for EvtxECmd, Rust evtx, libevtx, Velociraptor; vendor incident-response blogs (Arctic Wolf and similar firms); SANS/DFIR community posts.
**Snowballing:** for the Arctic Wolf article, Shin et al. 2016, and the ICDF2C 2017 carving paper, check references (backward) and citing works (forward) via Google Scholar/Semantic Scholar.

**Seed search strings** (adapt syntax per database; add synonyms you discover):
1. `EVTX recovery anti-forensic`
2. `Windows event log clearing recoverable evidence`
3. `EVTX file carving`
4. `Windows event log tampering detection`
5. `deleted event log forensic recovery`
6. `event log clearing incident response`
7. `SSD TRIM forensic recoverability`
8. `forensic tool validation event logs`
9. `digital forensic tool error rate reproducibility`
10. `Windows event log anti-forensics evaluation`
11. `log clearing MITRE ATT&CK detection`
12. `Volume Shadow Copy event log recovery`
13. `unallocated space file carving success rate`
14. `forensic tool version regression results differ`
15. `log tampering ground truth experiment`
16. `N-version forensic tool agreement`
17. `digital forensics anti-forensic techniques survey`

**Inclusion:** addresses EVTX/Windows event logs; or log clearing/anti-forensics; or carving/recovery of deleted forensic artifacts; or forensic tool validation methodology; or SSD/disk recoverability; or provides a method we rely on. Any year for foundational methodology (NIST CFTT, Schuster 2007); prefer recent (2023+) for tool-specific claims given how fast this area moves. **Exclusion:** general SIEM/anomaly-detection ML papers with no anti-forensic or recovery angle; marketing material without technical content; duplicate versions (keep latest, note the rest).

**Search log (mandatory):** record every query in `docs/lit/SEARCH_LOG.md` with database, exact string, filters, date, result/screened/selected counts, and notes. Three-pass screening: title/abstract, skim, full read for anything relevant.

## 6. Reading and extraction

Use the per-source note template in `docs/lit/notes/S-nnn.md`:

```text
# S-nnn  <short title>
Citation:        authors, title, venue, year, DOI/URL
Type:            peer-reviewed | preprint | vendor | practitioner | tool docs/changelog | dataset
Access:          date accessed, version/commit if software, read depth (full/partial)
Aim:             one or two sentences, own words
Technique(s) covered:  which anti-forensic technique(s), if any
Data:            real | synthetic | mixed; sizes; where from; licence
Tools/versions:  what was tested, with versions
Ground truth:    none | own | third-party (how obtained)
Metrics:         what was measured
Key findings:    own words, with section/page for each
Limitations:     stated by authors, and observed by you (INFERENCE)
Relation to our contributions:  C1..C5 each yes | partial | no, with why
Quotable facts:  short quotes (<15 words) with location, or numbers with units
How we would cite it / what it supports in the paper:
Status label:    VERIFIED | ...
```

## 7. Our contributions (the novelty yardstick)

- **C1** Reproducible, ground-truthed measurement of how much event-log evidence survives real anti-forensic techniques, across techniques and real disk/OS configurations.
- **C2** A mapping of *where* surviving evidence lives (chunk slack, unallocated space, VSS, other artifacts) per technique.
- **C3** Measurement of whether current forensic tools, and old vs current releases of them, recover and/or flag this evidence.
- **C4** Measurement of whether recovered (or missed) evidence changes the answer to fixed investigation questions.
- **C5** A disagreement-aware, abstaining checker that flags records predating a logged clear event.

## 8. Novelty assessment

Maintain `docs/lit/NOVELTY_ASSESSMENT.md`, starting from the provisional table already in `LITERATURE_CHECK_REPORT.md` Section 3:

| Work (S-id) | What it did | Technique(s) | Tools/versions | Ground truth? | Config factors tested? | Consequence measured? | Checker/mitigation? | C1 | C2 | C3 | C4 | C5 | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

End with a written verdict per contribution: `OPEN`, `PARTLY COVERED` (by which works, what remains), or `COVERED`.

**Escalation rule:** if any paper, thesis or mature tool release covers three or more of C1 to C5, or any one of them in full detail, stop other work, write `docs/lit/NOVELTY_ALERT.md` (what, where, why it matters, your proposed narrowing of the claim) and tell the advisor immediately. Given how fast this area is moving (Section 10 of the master document), also re-check EvtxECmd, Rust evtx and Velociraptor release notes/changelogs at least once a month and alert if any of them ships pre-clear-record flagging.

## 9. Verify what the project already says

Open `LITERATURE_CHECK_REPORT.md` Sections 2, 6 and 7, and `docs/SOURCES.md`. Every item still marked SNIPPET or UNVERIFIED there must be read in full and its status updated. Priority items (from that report):

1. Shin, Cheon, Kim 2016 (J. KIISC) — recovery algorithm and reported success rates; read in full (Korean-language; note if translation is needed).
2. The 2017 ICDF2C EVTX carving paper — confirm authorship and method; read in full.
3. The Velociraptor methodology paper's single lab scenario (log cleared, Prefetch/USN still support detection) — read in full; confirm exactly what it does and does not measure.
4. HunterAgent — read enough to state precisely what it does, so our non-AI contribution is clearly distinct.
5. The supply-chain-attack observability paper's 37/47 figure — confirm context; this is adjacent evidence, not EVTX-specific.
6. Schuster 2007 (DFRWS) and the format documentation (libevtx) — confirm the exact mechanism of what `wevtutil cl` truncates/resets, to ground Section 5.1 of the master document.
7. SSD/TRIM recoverability papers (Hadi et al.; the AUT thesis) — read in full; extract concrete guidance for the configuration matrix (Section 5.3 of the execution file).
8. NIST CFTT and tool-validation methodology sources — read in full; extract the specific statistical/reporting practices we should follow (error rate definitions, repeatability).
9. EvtxECmd 2026.10.0 release notes and Rust evtx PR #330 — re-open and record exact wording (already partially verified; confirm nothing has since been superseded by a newer release).
10. Corpus licences: EVTX-ATTACK-SAMPLES (GPL-3.0) and evtx-baseline (Apache-2.0) — verify from each repo's own LICENSE file at a specific commit.
11. Velociraptor carve_evtx PR — check current merge/release status.
12. Mimikatz `event::clear` — confirm this is still a maintained, openly available feature, and what institution policy allows (flag to the advisor/student — this is a policy question, not just a literature one).

## 10. Deliverables and paths

| File | Content |
| --- | --- |
| `docs/lit/SEARCH_LOG.md` | Every query, database, date, counts |
| `docs/lit/LITERATURE_MATRIX.md` | One row per source: ID, citation, theme(s), type, read depth, C1-C5 relevance, status label |
| `docs/lit/notes/S-nnn.md` | One note per read source |
| `docs/lit/NOVELTY_ASSESSMENT.md` | Section 8 table and verdicts |
| `docs/lit/CLAIMS_TO_VERIFY.md` | Section 9 list with evidence and status |
| `docs/lit/OPEN_QUESTIONS.md` | Anything unresolved |
| `docs/SOURCES.md` | Updated register; continue IDs from where `LITERATURE_CHECK_REPORT.md` left off (S-046 on); read depth kept honest |
| `paper/refs.bib` | One entry per source cited in the paper; key equals the `S-nnn` ID; DOI included |
| `docs/lit/SUMMARY.md` | Two pages: what is known, what is open, recommended framing, risks |

## 11. Reporting back

Send the advisor chat, at the end of each task and at the end of the review: tasks completed, files added (paths and commit hashes), status counts per label, any `NOVELTY_ALERT`, and open questions. Use the hand-off block in `docs/CONVENTIONS.md` for any result not yet committed.

## 12. Definition of done

- Every seed query logged on every listed database, plus grey-literature and snowballing passes.
- Every theme A to J has sources or a recorded "not found" statement with log references.
- Every source cited anywhere has a note, a register entry, a BibTeX entry and a status label; none is SNIPPET.
- Every item in Section 9 is VERIFIED or explicitly UNVERIFIED with reason.
- Novelty assessment has a verdict per contribution with evidence.
- `SUMMARY.md` written. All files committed or handed to the advisor.

## 13. Stop and ask the advisor when

- A source contradicts the master document, `LITERATURE_CHECK_REPORT.md`, or the decision log.
- You find work that overlaps our contributions (Section 8).
- A licence prevents using a corpus or tool as planned.
- Mimikatz or another technique turns out to be unavailable, blocked, or against institution policy.
- You cannot access a source and cannot verify a claim that matters.
- You think the design, scope or research questions should change.

## 14. Hygiene

Work only from sources you can open. Keep quotes short. Do not store paywalled PDFs in the repo; store the citation, DOI and your notes. Do not guess at anything because it sounds plausible. A clearly marked gap is better than a confident error.

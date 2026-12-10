# LIT-3 handoff (10 Dec 2026): what was done, what was not, how to continue without repeating work

Read this after `SUMMARY.md`. It is written for the next session (the master AI or a human). Everything below is in this repo; nothing depends on the chat it came from.

## 1. How this task was run (important for judging the evidence)
- Task spec: `docs/01_LITERATURE_AND_VERIFICATION_INSTRUCTIONS.md`, executed by a Claude chat session working with the student (initials SG).
- **The session had web search and fetch only, no database access.** dfrws.org, researchgate.net and sciencedirect.com blocked its fetcher (bot detection), and fetch refuses URLs it did not see in a search result. So no IEEE, ACM, ScienceDirect, SpringerLink, Scholar, dblp, arXiv or Semantic Scholar query was run by the AI itself.
- The student supplied (a) PDFs and screenshots of papers the AI could not fetch, and (b) the results of Google Scholar and IEEE Xplore queries, pasted as text or BibTeX. The student then stopped manual searching (10 Dec 2026). Later searching is by Claude's web search only and is labelled as such in `SEARCH_LOG.md`.
- **PDFs are not committed** (copyright). The student holds them locally: Schuster 2007, Guttman et al. 2011, Velociraptor arXiv v1, NIST IR 8354, Palmbach & Breitinger 2020, Conlan et al. 2016, Freiling & Hösch 2018, CAFE, Indicator of Inconsistency, Paul 2026, and screenshots of Hughes & Karabiyik 2020 (the Wiley reader allowed no download).

## 2. Status of the 7 sub-tasks in the LIT-3 prompt
| # | Sub-task | Status |
|---|---|---|
| 1 | DFRWS APAC 2026 Velociraptor paper | PARTIAL: abstract only (S-064); the dfrws.org entry has no download. Verdict unchanged. |
| 2 | Schuster 2007 full body | DONE (S-007) |
| 3 | S-039 Hughes & Karabiyik full text | DONE (S-039, from screenshots) |
| 4 | S-041 full text and NIST IR 8354 | DONE (S-041, S-065); NIST Chapter 5 only keyword-searched |
| 5 | Snowballing from S-022, S-025, S-026, S-027 | NOT DONE (needs Scholar / Semantic Scholar citation views). Only backward snowballing from S-067 was done (S-068, S-069) |
| 6 | 17 seeds x 9 databases | NOT DONE except Google Scholar (14 seeds as the student ran them, rows 55-57 and 67-80) and IEEE Xplore (seeds 4, 11, 15 plus three supplementary Theme I strings, rows 60-65). Themes I and J barely touched; Theme J not run |
| 7 | Log every query | DONE for everything run (SEARCH_LOG rows 44-80 and follow-up rows) |

## 3. Sources added or changed (IDs S-064 to S-075; new notes in `notes/`)
The prompt said S-060 was the next free ID; S-060 to S-063 were already used in `LITERATURE_MATRIX.md`. New IDs start at **S-064**; the next free ID is **S-076**. SOURCES.md's main table jumps from S-059 to S-064 because S-060 to S-063 live only in the matrix.

| ID | Source | Depth | One-line value |
|---|---|---|---|
| S-007 | Schuster 2007 (rewritten) | full | Only statement on clearing is a record-counter reset; recovery from slack and unallocated space already described in 2007 |
| S-027 | Velociraptor arXiv v1 (corrected) | full | Two case studies, only one on log clearing; no recovery measurement |
| S-039 | Hughes & Karabiyik 2020 | full | Argues for quantified uncertainty and reference data |
| S-041 | Guttman et al. 2011 | full | CFTT method; argues bare error rates are not meaningful |
| S-064 | Velociraptor, DFRWS APAC 2026 version | abstract | Different case studies from the arXiv version |
| S-065 | NIST IR 8354 | full (Ch. 5 keyword-only) | Systematic vs random errors; error taxonomy 4.10.2; TRIM; version drift |
| S-066 | Fan 2017 SANS, clock backdating | snippet | Theme G lead |
| S-067 | Palmbach & Breitinger 2020 | full | Event 104 after a clear; no recovery of cleared EVTX attempted |
| S-068 | Conlan et al. 2016 | full | Taxonomy places log wiping under artifact wiping |
| S-069 | Freiling & Hösch 2018 | full | Blind forged-vs-original experiment; false positive from logging-service gaps |
| S-070 | GHOST (ICONICA 2026) | abstract | Gap-based detection of deleted cloud logs, 10 trials |
| S-071 | CAFE (FSI:DI 58) | full | Closest prior work to RQ7; EventLog clear detected via 1102/104; Wilson CIs |
| S-072 | Indicator of Inconsistency paper (FSI:DI 58) | full | Same project as S-046; Security.evtx clear detected via 1102 + USN |
| S-073 | Corrobora (Forensic Focus) | snippet | Unevaluated open-source idea |
| S-074 | Paul 2026 | full | Log clearing in 42.9% of coded CISA incidents |
| S-075 | Hennelova et al. 2025 | abstract | Log-deletion impact with precision/recall/F1; full text still wanted |

## 4. Verdicts and wording changes (details in `NOVELTY_ASSESSMENT.md`)
- **RQ1-RQ6: no paper read measures survival or recovery of cleared EVTX content, tool recovery, or version drift.** Still worded "not found in the searches logged", never "no prior work exists".
- **RQ7 (checker) must be repositioned.** CAFE (S-071) and IoI (S-072) already detect clears from witnesses (1102/104, USN truncation) and do cross-artifact verification. Not new: cross-artifact consistency checking, clear-witness detection, Wilson intervals. Still distinct: flagging recovered pre-clear records and abstaining when recovery tools disagree, scored against a ledger.
- **Error-rate wording (C5 / Phase S):** S-041 and S-065 argue against bare "error rates"; S-039 argues for quantified uncertainty. Report measured rates with confidence intervals on a stated test set and configuration, not as "the error rate of the technique". Adopt the NIST IR 8354 Sec. 4.10.2 error vocabulary (incompleteness, existence, alteration, association, corruption, misinterpretation). Cite CAFE for the Wilson interval convention.
- **Credit Schuster 2007** (and Shin 2016, ICDF2C 2017) for "records can be recovered outside the live file"; do not present that as new.
- Motivation statistic: log clearing in 21 of 49 (42.9%) coded CISA incidents (S-074); note the caveat that advisories are biased to high-profile cases.
- Edits made to existing files: `DESIGN.md` Section 3 got a dated note (no verdict change); `NOVELTY_ASSESSMENT.md`, `CLAIMS_TO_VERIFY.md`, `SEARCH_LOG.md`, `SOURCES.md`, `LITERATURE_MATRIX.md`, `TASKLOG.md` updated in place; `notes/S-027.md` corrected; `notes/S-007.md` and `S-046.md` updated.

## 5. What still needs doing (do not repeat what is listed as done)
1. **Check `SEARCH_LOG.md` Part A and A2 before running any query.** Rows 1-43 (earlier sessions) and 44-80 (this one) are done. Next row number is 81.
2. **Database sweep.** Not yet queried at all: ACM DL, ScienceDirect/FSI:DI, SpringerLink, arXiv search, dblp, Semantic Scholar, DFRWS archive search. Google Scholar and IEEE Xplore: remaining seeds only for IEEE (seeds other than 4, 11, 15), and Theme J everywhere. A human with institutional access is needed for IEEE/ACM/ScienceDirect/SpringerLink.
3. **Snowballing** (backward and forward) from S-022, S-025, S-026, S-027 and, newly worth doing, S-071 and S-072 (forward citations will show who responded to CAFE and IoI).
4. **Read in full when access allows:** the DFRWS APAC 2026 Velociraptor paper (S-064), Hennelova et al. 2025 (S-075), NIST IR 8354 Chapter 5, and the unread leads in `SOURCES.md` (Nordvik & Axelsson 2022 on exFAT timestamp divergence, Lee et al. 2023 on ReFS $LogFile wiping tools, Nabuurs et al. 2025, Okoye et al. 2026 SoK, Horsman 2024, Stoykova & Franke 2023, Savoldi et al. 2012, Wundram et al. 2013).
5. **Lab questions** that no source can answer stay in `CLAIMS_TO_VERIFY.md` Section B (for example what bytes a clear leaves in the EVTX file, whether event 104/1102 behave as the papers describe on our build).

## 6. Conventions used (keep consistent)
- Status labels exactly as defined in the spec (VERIFIED / SNIPPET / SECONDHAND / UNVERIFIED / INFERENCE); "abstract only" and "full text" are stated in the label line.
- Notes use the S-024 template; no quote over 15 words; INFERENCE items marked inline.
- Negative results go in `SEARCH_LOG.md` Part C as "not found in searches X on date Y".
- Strict AND queries in IEEE Xplore return nothing easily; broader variants are still to be run.

## 7. Commit and delivery
Work was committed on branch `task/LIT-3-database-sweep` (squashed to one commit for delivery). The AI could not push (no GitHub credentials); the student applies the patch with `git am` and opens the PR. Only files under `docs/` were staged.

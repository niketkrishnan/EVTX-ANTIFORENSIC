# LIT-4 handoff (12 Dec 2026): what was done, what was not, how to continue

Read after `SUMMARY.md` and `LIT-3_HANDOFF.md`. Everything needed is in this repo.

## 1. How this was run (judge the evidence accordingly)
- Two advisor passes in a chat session with **web search and page fetch only**. No IEEE, ACM, ScienceDirect, SpringerLink, Scholar, dblp, Semantic Scholar or DFRWS-archive query was run as a database query. Rows 81-103 of `SEARCH_LOG.md` are logged as such and **do not count toward the 17 seeds x 9 databases requirement**.
- Pages that blocked or were not reachable: closed-access papers (Wundram 2013, Hennelova 2025, FSI:DI articles behind ScienceDirect), publisher reader pages.
- Student-supplied results: the `EvtxECmd --version`, `--help` and `--rr` console output from the lab VM (12 Dec 2026). That output is not yet in the evidence log.

## 2. What was done
| Item | Where | Result |
|---|---|---|
| 14 of 17 seed strings tried as web queries (1, 2, 5, 7-17) | SEARCH_LOG rows 81-96 | Nothing that changes the novelty position. Most hits were already in the repo |
| Full read: Schneider et al. SoK (arXiv:2604.05770) | S-077 | Supports the framing; names anti-forensics for tool testing as a gap; no EVTX-recovery paper in it |
| Full read: Craiger et al. 2011 (NIJ) | S-076 | Version-limit argument; no error numbers in the body |
| Full read: Courrejou & Garfinkel 2011 (carvers) | S-081 | No best carver, combine several; method precedent for ground truth |
| EvtxECmd 2026.11.0 `--rr` | S-078, CLAIMS F1 | Release confirmed; present on the lab VM; first run recovered 0 records, reported 93 / 0 / 60 / 52 unreadable slack candidates |
| Hayabusa-evtx issue #101 | S-079, CLAIMS F4, Q9 | Crafted-chunk test only; do not cite as real-world evidence |
| Abstract-level or snippet-level: Wundram 2013, Horsman 2024 (two papers), Lyle & Horsman 2021, OSAC 2022, Nabuurs 2025, an IJIS 2025 SLR | S-082 to S-088 | See each note |
| Cross-check of the lab's T-4 result against the `--rr` run | CLAIMS F6, F7, Q14 | libevtx and EvtxECmd `--rr` give identical slack counts on all four files; the T-4 headline that only libevtx detects slack is incomplete |
| New claims, questions, novelty update, tool-version note, task log | CLAIMS F1-F5, Q7-Q13, NOVELTY update, TOOLS.md, TASKLOG | Done |

## 3. What was NOT done (and why)
1. **The 9-database sweep.** ACM DL, ScienceDirect/FSI:DI, SpringerLink, arXiv search, dblp, Semantic Scholar, DFRWS archive search were not queried as databases; IEEE Xplore and Google Scholar are partly done by the student (LIT-3). Theme J has not been run anywhere. Needs a person with institutional access.
2. **Citation-index snowballing ("cited by")** from S-022, S-025, S-026, S-027, S-071, S-072. Needs Google Scholar or Semantic Scholar.
3. **Not attempted in this pass:** Okoye et al. 2026 SoK, Nordvik & Axelsson 2022, Lee et al. 2023 (ReFS $LogFile), Stoykova & Franke 2023, Savoldi et al. 2012, Lees 2013, Schmitt 2018, Kobayashi & Suzuki 2018, Yutin et al. 2020, Woods 2023.
4. **Full reads still wanted (need PDFs):** S-064 (DFRWS APAC 2026 Velociraptor paper), S-075 (Hennelova 2025), NIST IR 8354 chapter 5, S-070 (GHOST), Horsman 2024 (both papers; open access at Cranfield), Appendix S1 of S-084, the OSAC guideline (S-086), Wundram 2013.
5. **Lab questions** that no source can answer (CLAIMS_TO_VERIFY section B and F): why the slack-candidate count differs per technique (93, 0, 60, 52; both libevtx and EvtxECmd agree on these, F6/F7); adding the `--rr` rows to `run_log.csv` (Q14); whether a raw byte-level copy of the live log differs from the `wevtutil epl` export (F2/F3).

## 4. Decisions waiting for the student or supervisor
- Q5 position against the IoI framework (recommend yes). Q9 cite Hayabusa issue (recommend no).
- Q10 document the ledger against Horsman 2024 / OSAC. Q11 error vocabulary (NIST IR 8354 or Horsman 2024). Q13 wording of the difference from Wundram 2013 and Schmitt 2018.
- Reposition the checker (RQ7) against CAFE and IoI as described in `NOVELTY_ASSESSMENT.md`.
- Target venue (design plan: weeks 5-6).

## 5. Caveats a reviewer should know
- Every "no tool does X" statement must be tied to exact tool versions. EvtxECmd 2026.11.0 has `--rr`; older text (Arctic Wolf S-022) predates it.
- `SEARCH_LOG` rows 81-103 and sources S-076 to S-088 are web-only. Labels in each note say what was and was not read.
- Some new sources are open access (Horsman, Cranfield repository), so reading them in full needs no institutional login.
- Keep tool and paper freshness in mind: run a short final re-sweep of tools and papers just before submission.

## 6. How to continue without repeating work
- Next free `SEARCH_LOG` row: **104**. Next free source ID: **S-089**.
- Check `SEARCH_LOG.md` Parts A, A2 and B before any query.
- Use the status labels VERIFIED / SNIPPET / SECONDHAND / UNVERIFIED / INFERENCE; say "abstract only" or "full text" in the label line. No quote over 15 words.
- Record negative results as "not found in searches X on date Y".
- Suggested order: (a) the person with access runs the database sweep and the "cited by" snowballing; (b) read the open-access Horsman papers and OSAC guideline in full; (c) read the PDFs listed in 3.4; (d) the lab writes the T-4 entry for the `--rr` run.

## 7. Delivery
Changes were prepared as a plain diff and committed by the student under the student's own name. Only files under `docs/` are touched.

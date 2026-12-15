# OPEN_QUESTIONS.md (8 Dec 2026)

Owner key: ADV = advisor/supervisor; STU = student/lab (NK); DB = database/supervisor literature session.

| # | Question | Owner | Status |
| --- | --- | --- | --- |
| Q1 | Does the installed Mimikatz build match the hash recorded in D-007? | STU | open — part of P0-5 |
| Q2 | Does `evtx_dump --carve --recover-records` actually label recovered post-clear records, resolving the S-022/S-023 conflict? | STU | open — see CLAIMS_TO_VERIFY B1/B2 |
| Q3 | Is Velociraptor PR #5063 merged, and in which release? | STU (retry with authenticated GitHub access) | open, blocked in sandbox by rate limit |
| Q4 | Does the DFRWS APAC 2026 version of the Velociraptor methodology paper (same authors as S-027) contain measurements the arXiv preprint lacks? | DB | open |
| Q5 | Should the paper explicitly position against the IoI Framework (S-046) in related work? | ADV | recommend yes, wording drafted in NOVELTY_ASSESSMENT.md |
| Q6 | Run the full Section 3 "Literature TODO" database search — still not done by anyone | DB | open, unchanged since DESIGN.md was written |
| Q7 | Does EvtxECmd 2026.11.0 `--rr` (S-078) recover anything from the E-026 file, and from raw copies of the other techniques' logs? The VM runs 2026.11.0 (E-025); `--rr` has never been used. Run it on the stored `data/results/*/after_Security.evtx` files. | STU | open, high priority |
| Q8 | Are before/after captures made with `wevtutil epl` valid ground truth for slack recovery? S-001 (this repo) says never to use exports as ground truth, and an export is a re-serialised file. Needs one raw copy (VSS or powered-off disk read) compared against the export for the same run. | STU + ADV | open, high priority; affects E-026 |
| Q9 | Should the Hayabusa limitation (S-079) be cited at all, given it is a crafted-chunk issue with no maintainer response? | ADV | open, lean no unless reproduced on real cleared logs |
| Q10 | Should the ledger and run metadata be documented against the Horsman 2024 ground-truth template (S-084) and the OSAC dataset guidelines (S-086), so the ground truth is defensible in the paper? | ADV + STU | open, recommend yes; needs Appendix S1 of S-084 read first |
| Q11 | Which error vocabulary to adopt: NIST IR 8354 section 4.10.2 (S-065) or Horsman 2024 (S-083)? | ADV | open; the repo currently leans to NIST IR 8354 |
| Q12 | Is arXiv:2604.05770 (S-077) the same work as the DTRAP 2026 paper 'Digital Anti-Forensics Research: The Next 10 Years' (doi:10.1145/3846198)? Cite the published version if so. | DB | open, needs publisher access |
| Q13 | How should the paper position against Wundram et al. 2013 (S-082) and Schmitt 2018, which already argue anti-forensics should drive tool testing? Suggested line: they test tools against adversarial inputs; we measure what survives tampering and how tools differ. | ADV | open |
| Q14 | Will the lab add EvtxECmd `--rr` rows to `run_log.csv` and correct the "only libevtx detects slack" wording (CLAIMS F6)? | STU / lab | open, high priority before any T-4 write-up |

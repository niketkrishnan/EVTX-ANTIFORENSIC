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

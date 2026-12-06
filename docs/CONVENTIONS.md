# Conventions

## Branching and commits

- One task per branch: `task/<ID>-<account>` (e.g. `task/P0-3-executorB`).
- Commit message: `<ID>: <what changed> [E-nnn] [R-...] [S-nnn]`.
- Claim a task in `TASKLOG.md` as `IN PROGRESS` before starting it. Do not start a task another account has claimed.

## IDs

- `E-nnn` — evidence entry (one per result), in `EVIDENCE_LOG.md`.
- `S-nnn` — source entry (any new external information), in `SOURCES.md`.
- `D-nnn` — decision/deviation entry, in `DECISIONS.md`.
- `R-...` — run ID, assigned by the component that produced the run (generator, adapter, experiment harness). Format: `R-<phase>-<sequence>`, e.g. `R-T-0001`.

## Status labels (Rule 13)

- `preliminary` — produced, not yet re-checked.
- `verified` — re-run / cross-checked per Rule 9 (surprising results) or otherwise confirmed.
- `frozen` — locked after pre-registration (Rule 8); used in the paper.

## Hand-off block (when an account cannot commit directly)

Used when an executor account cannot push to the repo and needs the student to commit on its behalf.

```text
HAND-OFF
Task ID:
Account:
Branch name:
Files (full content or diff):
Commit message to use:
TASKLOG row to add:
EVIDENCE_LOG rows to add:
SOURCES rows to add (if any):
DECISIONS rows to add (if any):
Notes/problems:
```

## File naming

- Manifests: `data/manifests/<corpus-name>.csv` — columns: `filename,size_bytes,sha256,url,license,commit`.
- Raw run outputs: hashed and referenced from `EVIDENCE_LOG.md`; not committed if large (Rule 11) — only manifest + hash + description.
- Tool installs/binaries: never committed; recorded in `docs/TOOLS.md` with source + SHA-256 of the release artifact.

## Who reads this

Every Claude account or person working on this project, per `02_PROJECT_EXECUTION_INSTRUCTIONS.md` Section 2.

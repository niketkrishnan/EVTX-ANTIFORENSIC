# V-2: Version drift classification

Classifies V-1's per-capture deltas (E-036, E-037, E-038) as fix / regression /
unknown, per `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md`'s V-2 spec. Written from
already-logged evidence -- no new runs in this document.

## evtx_dump: 0.8.5 (2019) vs 0.16.1 (current) -- E-036

**Normal-mode parsing (no recovery flag), all 18 real Phase T captures:**
Classification: **no delta**. Identical record counts, exit code 0, zero stderr,
both versions, on every one of the 18 files. This is the expected, confirmed-clean
baseline case -- not every version pair needs to show drift, and finding none here
is itself evidence that the recovery-mode gap below is specific to that capability,
not a general reliability difference between the two builds.

**Recovery mode (`--recover-records`):**
Classification: **capability gap, not a fix/regression** -- 0.8.5 does not have an
equivalent flag at all (confirmed via the binary's own `--help` output). This is a
categorical absence, not a behavioral difference on the same input the way a
fix/regression classification implies. Direct consequence for this project: a
2019-era tool structurally could not have found any of this project's M1/M2
all-tools-miss findings (E-034/E-035's 23-record and 2-record cases), regardless of
how it was run against those files -- the capability to look did not exist yet. This
is the single most citable V-2 finding for the paper: it forecloses the objection
"maybe older tooling would have found this anyway."

## EvtxECmd: 2026.5.0 (old) vs 2026.11.0 (current) -- E-037

**Normal-mode parsing, all 18 real Phase T captures:**
Classification: **no delta**. Identical record counts, zero parsing errors, both
versions, consistent with evtx_dump's finding above.

**Recovery mode (`--rr`):** NOT independently re-tested in this V-1 pass -- 2026.5.0
pre-dates `--rr`'s introduction by 5 months per the vendor's own changelog (already
established, not re-confirmed by direct flag-absence testing the way evtx_dump's gap
was). Classification: **unknown** (not misclassified as "no delta" or assumed
equivalent to evtx_dump's confirmed gap) -- worth a direct `--help`/flag-absence
check on the actual 2026.5.0 binary before citing this as confirmed the same way
evtx_dump's gap is, even though the changelog-based inference is almost certainly
correct.

## Side finding, not itself a version delta: snapshot-restore timestamp artifact

E-037 surfaced a "time went backwards" anomaly (three identical timestamps across 3
independent files sharing the same snapshot history) that is NOT a version-drift
finding -- it is an artifact of the snapshot-restore workflow itself, unrelated to
which tool version is used (both old and current EvtxECmd reported it identically).
E-038 resolved this directly: every backward jump lands exactly on a clear-event
cutover boundary (the classification's own signature, not a threat to it) for the
two files with real survivor counts, and the remaining jumps in the "before" files
are ordinary clock jitter unrelated to any clear event. **No classification needed
here under V-2 (it is not a tool-version delta) -- included in this document only so
a reader of E-037 does not mistake it for one.**

## Summary table

| Tool | Mode | Delta | Classification |
|---|---|---|---|
| evtx_dump | normal | none | no delta (clean baseline) |
| evtx_dump | recovery | 0.8.5 lacks the capability entirely | capability gap |
| EvtxECmd | normal | none | no delta (clean baseline) |
| EvtxECmd | recovery (`--rr`) | not directly tested on 2026.5.0 | unknown (changelog-inferred, not flag-confirmed) |

## What's still open for V-2

- Direct flag-absence confirmation of EvtxECmd 2026.5.0's `--rr` gap (currently
  changelog-inferred only, unlike evtx_dump's directly-confirmed gap).
- Velociraptor and libevtx are both named in P0-4's tool matrix but have no
  old/current version pair tested under V-1 at all -- the plan's V-1 spec names
  "EvtxECmd/evtx pre/post 2026.10.0; Rust evtx pre/post PR #330" specifically, so
  this may be in-scope as-is (2 of 4 tools, by design) rather than a gap -- worth
  a one-line confirmation from the student/advisor rather than assuming either way.

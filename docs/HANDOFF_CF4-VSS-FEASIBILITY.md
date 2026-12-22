# Hand-off: CF-4-VSS-feasibility (first pass -- is VSS even usable here)

Per `docs/CONVENTIONS.md`'s hand-off block. This session has no VM access. Nothing
about VSS is currently documented anywhere in the repo -- this is genuine first-pass
feasibility work, not a gap-fill. Designed to run alongside Task AI's own work
without touching any file or run-ID it uses (see "No collision" below).

## Why this, and why now

`docs/DECISIONS.md` D-019 found that `DESIGN.md`'s RQ2 scopes VSS in (and the schema
itself has a dedicated `recovered-from-VSS` status) but no task was ever defined for
it. This is CF-4, newly added to `docs/02_PROJECT_EXECUTION_INSTRUCTIONS.md`. It is
orthogonal to D-018/D-020's open TRIM-on-raw-disk-pilot question -- VSS is a
different recovery mechanism (shadow-copied blocks, not unallocated disk space), so
it stays relevant regardless of how that question resolves.

## Step 1: feasibility check (do this before anything else -- may end the task here)

VSS requires System Protection / Volume Shadow Copy Service to actually be enabled
and have shadow storage allocated -- this is **not guaranteed on a fresh Server 2022
Evaluation install** (unlike client Windows, Server editions do not enable System
Restore by default). Check before assuming it works:

```powershell
# Is the VSS service even running / startable?
Get-Service VSS

# Does the volume have any shadow copies right now?
vssadmin list shadows

# Is shadow storage configured at all for C:?
vssadmin list shadowstorage
```

If `vssadmin list shadows` reports "No items found" and shadow storage is
unconfigured, VSS is simply not in use on this VM -- **that is itself a valid,
complete CF-4 result** (CF-4's own done-when criterion explicitly allows "VSS
unavailable/disabled on this VM" as an outcome). Log it as such (see EVIDENCE_LOG
template below) and stop -- do not spend VM time manufacturing an artificial VSS
setup that doesn't reflect how this lab environment has actually been run so far,
since that would not be testing what CF-4 asks about (whether evidence already
surviving in VSS as a natural consequence of this environment's real configuration).

If instead `Enable-ComputerRestore` or a scheduled System Protection task has been
silently on since VM setup (worth checking, not assuming), shadow copies may already
exist from BEFORE a clear technique ran -- in which case skip to Step 3 directly,
since you may already have exactly the before-clear VSS snapshot this task needs,
at zero additional VM time.

## Step 2 (only if VSS needs enabling): minimal setup

```powershell
# Enable System Protection on C: with a small, bounded shadow storage allocation
# (do not use an unbounded/large allocation -- this is a feasibility check, not
# production configuration)
Enable-ComputerRestore -Drive "C:\"
vssadmin resize shadowstorage /for=C: /on=C: /maxsize=2GB

# Force one shadow copy to exist, timestamped BEFORE any clear technique runs
Checkpoint-Computer -Description "CF-4-VSS-baseline" -RestorePointType "MODIFY_SETTINGS"
vssadmin list shadows  # confirm it actually created one
```

## Step 3: run ONE priority technique, then check the VSS snapshot

Use `wevtutil-cl` first (CF-1's own prioritization: "wevtutil cl, PowerShell API").
**Use a run-id namespace that cannot collide with anything existing or in progress**
-- `wevtutil-cl-CF4vss-run-001`, not `run-00N` under any existing scheme.

```powershell
# 1. Confirm the pre-run shadow copy from Step 2 exists and predates this run
vssadmin list shadows

# 2. Run the technique exactly as Invoke-WevtutilCl.ps1 normally does
.\Invoke-WevtutilCl.ps1 -ScenarioId "wevtutil-cl-CF4vss" -RunId "run-001"

# 3. Access the Security.evtx INSIDE the shadow copy (not the live, now-cleared file)
#    The shadow copy exposes a device path like \\?\GLOBALROOT\Device\
#    HarddiskVolumeShadowCopy1\ -- get the exact path from vssadmin's output
#    (DeviceObject field), then copy the shadowed Security.evtx out to compare:
Copy-Item "\\?\GLOBALROOT\Device\HarddiskVolumeShadowCopyN\Windows\System32\winevt\Logs\Security.evtx" `
    -Destination "Z:\data\results-CF4\wevtutil-cl-CF4vss-run-001\vss_snapshot_Security.evtx"
```

Then compare `vss_snapshot_Security.evtx` (pre-clear, from the shadow copy) against
the technique's own ledger (same ledger format as every other run in this project)
to see whether the shadow copy's version of the file still has the pre-clear
records that the LIVE after-clear file lost. This is a direct, simple comparison --
no new tooling needed, the existing `src/adapters/evtx_dump_adapter.py` (Linux side)
can parse `vss_snapshot_Security.evtx` exactly like any other `.evtx` file once it's
committed and available for analysis.

## No collision (read before starting)

- New top-level results directory: `data/results-CF4/`, not `data/results/` or any
  `-M{1,2,3}` folder -- nothing here touches existing data.
- New run-id convention: `*-CF4vss-run-NNN`, distinct from both the M-series
  (`run-001`..`run-003`, `-M1-run-001` etc.) and the raw-disk pilot's own naming
  (check what Task AI's E-039..E-046 commits actually used before picking a run-id,
  to be certain there's no overlap).
- Does not touch `scripts/checker.py`, `src/adapters/`, `src/runner/`, or anything
  Task AI's raw-disk pilot track has been editing.
- If Task AI is mid-run on the SAME VM when this starts: **do not run both at
  once** -- this needs its own snapshot restore (T-2's verified workflow) just like
  every other run in this project, which only one session can be doing at a time
  on a single VM instance. Coordinate timing with whichever session has the VM
  first, same as any two sequential runs always have been.

## After running: log it properly (same convention as everything else)

- EVIDENCE_LOG entry: whether VSS was available/enabled, what was found (survived
  intact / partially survived / fully absent from the shadow copy too), hash of
  both the live after-clear file and the shadow-copy file.
- TASKLOG row for CF-4, updating its current "NOT STARTED" status in
  `docs/TASKLOG.md`.
- If VSS turned out to be unavailable (Step 1 stops here): log that finding too --
  a documented "not applicable in this environment" is a real, citable result for
  CF-4's done-when criterion, not a null outcome to omit.

# Hand-off: CF-5-other-artifacts (Prefetch / USN journal / registry survey)

Per `docs/CONVENTIONS.md`'s hand-off block. This session has no VM access. Unlike
CF-4 (VSS, genuinely starting from nothing), this one has real leads already sitting
in the literature review -- worth reading those notes before running anything,
since they tell you exactly what to look for rather than surveying blind.

## Why this, and what's already known

`docs/DECISIONS.md` D-019 found CF-5 (this task) was scoped in `DESIGN.md`'s RQ2 but
never given a task ID until this pass. It is a **scoped survey, not full forensic
analysis of each artifact type** (per CF-5's own done-when criterion) -- the goal is
"does this artifact incidentally retain evidence of the clear technique running,"
not an exhaustive study of each artifact in its own right.

Two leads already found during this project's own literature review, worth
confirming directly rather than re-deriving from scratch:

1. **Prefetch**: `docs/lit/notes/S-067.md` (Palmbach & Breitinger-adjacent source)
   notes "wevtutil in Prefetch" as an established witness -- i.e. running
   `wevtutil.exe` leaves a `.pf` Prefetch file naming it, which survives even after
   the event log itself is cleared. `docs/lit/NOVELTY_ASSESSMENT.md` independently
   confirms this same point ("already detect that an event log was cleared using
   witnesses... wevtutil in Prefetch"). This needs confirming on THIS project's own
   VM/techniques, not just cited secondhand -- also check whether `powershell.exe`
   (for `Clear-EventLog`), `mimikatz.exe`, and whatever Invoke-Phant0m's underlying
   process is each leave their own Prefetch entries, since the literature only
   confirms `wevtutil.exe` specifically.
2. **USN journal**: the same notes mention a "USN truncation" witness -- when an
   EVTX file is cleared (truncated/rewritten), the USN journal (`$Extend\$UsnJrnl`
   on NTFS) should show a corresponding file-truncation/overwrite change record for
   `Security.evtx` even after the live file no longer shows the old content. Needs
   confirming directly; S-067 itself only names deleting the whole journal
   (`fsutil usn deletejournal`), not reading it for truncation-event evidence of
   the kind this project's techniques would leave.

Registry has no specific lead from the literature review -- this is where "scoped
survey, not exhaustive" matters most: check `HKLM\SYSTEM\CurrentControlSet\Services\
EventLog\Security` for anything that changes around a clear event (e.g. a
`LastClearTime` or similar key some sources mention for the *EventViewer-GUI* clear
action specifically -- check whether `wevtutil cl` / the PowerShell API / Mimikatz /
Invoke-Phant0m populate it the same way a GUI clear would, since they bypass the GUI
entirely and may not).

## What to run (one pass per technique, not a repeated matrix -- CF-5's done-when
criterion is "each priority technique checked at least once")

For `wevtutil-cl` and `clear-eventlog` (CF-1's named priority techniques) at minimum;
extend to `mimikatz-clear`/`invoke-phant0m` if time allows, same scope rule.

```powershell
# BEFORE running the technique: note current Prefetch dir contents and USN journal
# current USN (so you can tell what's NEW afterward, not what was already there)
Get-ChildItem C:\Windows\Prefetch\*.pf | Select-Object Name, LastWriteTime
fsutil usn readjournal C: | Select-Object -Last 1   # note current USN cursor

# Run the technique as normal (reuse CF-4's run-id discipline: a namespace that
# can't collide, e.g. "wevtutil-cl-CF5artifacts-run-001")
.\Invoke-WevtutilCl.ps1 -ScenarioId "wevtutil-cl-CF5artifacts" -RunId "run-001"

# AFTER: did a new/updated Prefetch entry appear for wevtutil.exe (or
# powershell.exe / mimikatz.exe / the Phant0m process, depending on technique)?
Get-ChildItem C:\Windows\Prefetch\*.pf | Select-Object Name, LastWriteTime

# Read the USN journal for entries between the before/after cursors, filtered to
# Security.evtx and any touched Prefetch files
fsutil usn readjournal C: | Select-String "Security.evtx|wevtutil"

# Registry check
Get-Item "HKLM:\SYSTEM\CurrentControlSet\Services\EventLog\Security" | Format-List *
```

## No collision

- New results directory: `data/results-CF5/`, new run-id namespace
  (`*-CF5artifacts-run-NNN`).
- Prefetch/USN/registry checks are read-only observations alongside an otherwise
  normal technique run -- they do not change what the technique itself does, so
  they can reuse the existing `Invoke-*.ps1` scripts unmodified.
- Same VM-exclusivity rule as CF-4: don't run concurrently with Task AI or the
  CF-4/TRIM-on session if they're using the VM at the same time.

## After running: log it

- EVIDENCE_LOG entry per technique checked: Prefetch entry found/not found (and for
  which process), USN truncation record found/not found, registry key
  changed/unchanged.
- TASKLOG row for CF-5.
- If a finding directly confirms or contradicts S-067/NOVELTY_ASSESSMENT's existing
  secondhand claims, say so explicitly (upgrades "cited secondhand" to "independently
  confirmed on our own VM/techniques" in the literature notes too, worth a one-line
  update to `docs/lit/NOVELTY_ASSESSMENT.md` if you have time).

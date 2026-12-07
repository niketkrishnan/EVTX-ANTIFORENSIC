# Snapshot-and-restore workflow (T-2)

## Procedure

1. Ensure the VM is at snapshot `clean-baseline-auditing-confirmed` (taken after
   P0-2's build + audit verification, see `docs/LAB_ENVIRONMENT.md`).
2. VirtualBox GUI: select the snapshot -> **Restore** -> **Start**.
   (Scriptable equivalent for later WSL-driven automation:
   `VBoxManage snapshot "EVTX-lab" restore "clean-baseline-auditing-confirmed"`,
   then `VBoxManage startvm "EVTX-lab" --type headless` or `gui`.)
3. Run whatever the scenario needs (e.g. `Generate-Ledger.ps1`, then later a
   technique script).
4. Shut down cleanly (not force-power-off) before the next restore.

## Verification (carried over from P0-2, 7 Dec 2026)

Restored 3 times from `clean-baseline-auditing-confirmed`. Each time, confirmed:
- Clean boot, no errors or unexpected prompts
- `systeminfo` output (OS Name/Version/System Locale/Time Zone) identical across
  all 3 restores and identical to the original baseline
- `auditpol /get /category:*` (filtered to the 5 relevant categories) identical
  across all 3 restores

Full detail: `docs/LAB_ENVIRONMENT.md` Section 6.

## Honest limitation: "hash-checked where feasible"

The execution doc's done-when condition mentions hash-checking the starting state
"where feasible." We did **not** hash the VM's virtual disk (VDI) file between
restores, and don't expect to be able to for a meaningful check: a running Windows
OS writes to disk on every boot regardless of snapshot (its own startup event-log
entries, scheduled-task executions like `DXGIAdapterCache`, time-service sync,
etc. -- see the TaskScheduler events observed during P0-2 verification). A
whole-disk hash would almost certainly differ run-to-run even from an identical
snapshot, for reasons that have nothing to do with the snapshot/restore mechanism
being unreliable. That's expected Windows behaviour, not evidence of a problem.

What **would** be a meaningful hash check, and is deferred to when it's actually
needed (T-3 onward, once real EVTX files are being captured as evidence): hashing
the *specific* EVTX file(s) under test immediately after a technique runs, before
and after any recovery tool touches them -- that's where hash integrity actually
matters for the paper's claims, and is already planned as part of the ledger's
`disk_image_hash_before`/`disk_image_hash_after` fields (see `docs/LEDGER_SCHEMA.md`,
currently a documented TODO, not yet implemented).

**Status: T-2 done**, with this limitation documented rather than silently assumed
to be covered.

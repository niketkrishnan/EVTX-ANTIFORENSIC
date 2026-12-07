# Ledger schema (Phase T ground truth)

Per master doc Section 5.1: "Ground truth never comes from tool majority vote."
The ledger is produced by querying `Get-WinEvent` immediately after each marker
event is generated, **before any anti-forensic technique runs** -- this is Windows'
own authoritative record of what existed, independent of EvtxECmd/Rust evtx/libevtx
(the tools we're testing *against* this ledger later).

One ledger file per run: `ledger_<scenario_id>_<run_id>.json`.

```json
{
  "scenario_id": "string -- e.g. 'wevtutil-cl-baseline'",
  "run_id": "string -- e.g. 'run-001', unique per repetition (at least 3 per technique per master doc 5.1)",
  "generated_at_utc": "ISO 8601 timestamp, host clock, when the generator script started",
  "environment": {
    "os_name": "from systeminfo, e.g. 'Microsoft Windows Server 2022 Standard Evaluation'",
    "os_version": "from systeminfo, e.g. '10.0.20348'",
    "system_locale": "e.g. 'en-us'",
    "time_zone": "e.g. '(UTC+05:30) Chennai, Kolkata, Mumbai, New Delhi'",
    "snapshot_name": "VirtualBox snapshot this run started from, e.g. 'clean-baseline-auditing-confirmed'"
  },
  "disk_config": {
    "disk_type": "virtual (VDI, SATA, SSD-emulated) | physical",
    "trim_state": "on | off | untested -- filled in once Phase C config matrix work starts; null for now",
    "disk_image_hash_before": "SHA-256 of the VDI file, captured BEFORE any marker events are generated -- TODO: requires VM powered off or VBoxManage internal snapshot-file hashing; not yet implemented",
    "disk_image_hash_after": "SHA-256 of the VDI file, captured AFTER the technique runs -- same TODO as above"
  },
  "technique": "null for pure ledger-generation runs; filled in by the technique script that consumes this ledger later (e.g. 'wevtutil_cl', 'powershell_clearlog', 'mimikatz_event_clear', 'invoke_phant0m', 'control_no_tampering')",
  "pre_tampering_events": [
    {
      "marker_id": "string -- unique per event, e.g. '<scenario_id>-<run_id>-0001'",
      "category": "logon | process_creation | account_management | service_install | scheduled_task",
      "log_name": "Application | Security | System",
      "event_id": "integer -- the Windows event ID actually observed (e.g. 4688, 4720, 7045, 4698)",
      "header_record_id": "integer -- Get-WinEvent's RecordId, queried immediately post-creation",
      "time_created_utc": "ISO 8601 -- Get-WinEvent's TimeCreated, converted to UTC",
      "raw_message_excerpt": "first ~200 chars of the event Message, for human sanity-checking -- NOT used programmatically as ground truth, header_record_id + event_id + log_name is"
    }
  ],
  "m_post_tampering_event_count": "integer -- how many additional/background events were generated AFTER the technique ran, to simulate continued system use (master doc 5.1: vary 0, few, many across runs). 0 for a ledger-generation-only run; filled in by the later technique-runner script.",
  "tool_versions": {
    "generator_script_version": "e.g. 'Generate-Ledger.ps1 v0.1'",
    "note": "recovery tool versions (EvtxECmd, evtx_dump, libevtx) get filled in by whichever script runs the recovery step, not here -- this ledger is technique-agnostic at generation time"
  }
}
```

## What's implemented vs. not yet (honesty per Rule 12)

- **Implemented**: `pre_tampering_events` generation and capture, `environment` block, basic JSON structure.
- **NOT yet implemented**: `disk_image_hash_before`/`after` (needs the VM powered off or a VBoxManage-level approach to hash the VDI without corrupting a running VM's disk state -- this needs its own design pass, likely driven from WSL via `VBoxManage` once the VM is shut down cleanly before/after each run); `trim_state` (Phase C work, later); linking a ledger to the technique that consumed it (that's the next script, not this one).
- **Deliberately out of scope for `Generate-Ledger.ps1` itself**: running the anti-forensic technique. This script only builds the "before" picture. A separate script (not yet written) applies a technique and the `m_post_tampering_event_count` background events, consuming this ledger as input.

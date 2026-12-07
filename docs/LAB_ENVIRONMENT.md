# Lab Environment (P0-2)

Status: **IN PROGRESS** — template below, fields marked `TODO (NK)` need to be filled
in from the actual VM once it exists. This is Windows-side work; it has to be done
on NK's machine (VirtualBox), not in a Claude sandbox.

## 1. Get a Windows image

Use a free Microsoft evaluation image (no licence cost, satisfies "Rs 0" constraint):

- Windows 10 Enterprise Evaluation (90 days): https://www.microsoft.com/en-us/evalcenter/download-windows-10-enterprise
- Windows 11 Enterprise Evaluation (90 days): https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise
- Windows Server 2022/2025 Evaluation (180 days, longer runway): https://www.microsoft.com/en-us/evalcenter/download-windows-server-2022

A Server evaluation gives more time before re-provisioning is needed; a desktop
edition (10/11) may be more representative of what the Arctic Wolf post and most
cited prior art actually describe. **Pick one and log the choice as a DECISIONS.md
entry with the reason** — this is exactly the kind of call the recording model wants
captured, not left implicit.

TODO (NK): which image did you pick, and why? -> add as `D-004` in DECISIONS.md.

## 2. VirtualBox VM settings

- **Type/Version**: Windows 10/11 (64-bit) or Windows Server, matching the ISO
- **RAM**: 4 GB minimum (8 GB recommended if the host can spare it — Windows Server
  and Sysmon-less auditing are lighter than a full Win11 desktop)
- **Disk**: VDI, **dynamically allocated**, at least 60 GB. TRIM pass-through for the
  virtual disk matters later for Phase C (CF-1) — note the disk controller
  (SATA vs NVMe) here now, since that determines whether TRIM/UNMAP can be passed
  through at all. SATA with "Solid-state Drive" ticked in VirtualBox's storage
  settings is the usual way to get TRIM behaviour through to the guest.
- **Network**: **Host-only Adapter** or **Internal Network** — NOT NAT, NOT Bridged.
  This VM must never reach the real network: it will be running Mimikatz (if
  policy allows) and deliberately destructive log-clearing techniques.
  VirtualBox: Settings -> Network -> Attached to: "Host-only Adapter" (create one
  in File -> Host Network Manager if none exists yet).

TODO (NK): record actual RAM/disk/network settings used, and VirtualBox version
(`VBoxManage --version`).

## 3. Record the build (done-when: "Build recorded with a command output")

Inside the guest, once Windows is installed and you're logged in, open PowerShell
as Administrator and run:

```powershell
systeminfo | findstr /B /C:"OS Name" /C:"OS Version" /C:"System Locale" /C:"Time Zone"
[System.Globalization.CultureInfo]::CurrentCulture
Get-Date
```

Paste the raw output here:

```
TODO (NK): paste systeminfo output
```

## 4. Enable auditing

Run each of these in an elevated PowerShell/cmd on the guest. These map directly
to the 5 categories P0-2 requires (logon, process creation with command-line
logging, account management, service install, scheduled task):

```powershell
# Logon/Logoff
auditpol /set /subcategory:"Logon" /success:enable /failure:enable
auditpol /set /subcategory:"Logoff" /success:enable /failure:enable

# Process creation
auditpol /set /subcategory:"Process Creation" /success:enable /failure:enable

# Command-line logging on process-creation events (Event ID 4688 gets the command line)
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit" /v ProcessCreationIncludeCmdLine_Enabled /t REG_DWORD /d 1 /f

# Account management
auditpol /set /subcategory:"User Account Management" /success:enable /failure:enable
auditpol /set /subcategory:"Security Group Management" /success:enable /failure:enable

# Service install (Event ID 7045 is logged by the Service Control Manager regardless
# of audit policy, but System log auditing / System Event category should still be on)
auditpol /set /subcategory:"Security System Extension" /success:enable /failure:enable

# Scheduled task (Task Scheduler's own Operational log, plus "Other Object Access
# Events" covers some scheduled-task security auditing)
auditpol /set /subcategory:"Other Object Access Events" /success:enable /failure:enable
wevtutil set-log "Microsoft-Windows-TaskScheduler/Operational" /enabled:true
```

Verify the policy actually took:

```powershell
auditpol /get /category:*
```

Paste the full `auditpol /get /category:*` output here (this is the "audit settings
verified" record, separate from the test-event verification in step 5):

```
TODO (NK): paste auditpol /get /category:* output
```

## 5. Verify auditing works (done-when: "verified by generating a test event")

Generate one event per category and confirm it lands in the relevant log:

```powershell
# Logon: just log off and back on, or:
whoami /logonid

# Process creation + command-line logging:
cmd.exe /c "echo P0-2-test-marker-$(Get-Random)"
Get-WinEvent -LogName Security -MaxEvents 5 | Where-Object {$_.Id -eq 4688} | Format-List

# Account management:
net user P0test TestPass123! /add
net user P0test /delete
Get-WinEvent -LogName Security -MaxEvents 10 | Where-Object {$_.Id -in 4720,4726} | Format-List

# Service install:
sc.exe create P0TestSvc binPath= "C:\Windows\System32\svchost.exe" start= demand
sc.exe delete P0TestSvc
Get-WinEvent -LogName System -MaxEvents 10 | Where-Object {$_.Id -eq 7045} | Format-List

# Scheduled task:
schtasks /create /tn "P0TestTask" /tr "cmd.exe" /sc once /st 23:59 /ru SYSTEM
schtasks /delete /tn "P0TestTask" /f
Get-WinEvent -LogName "Microsoft-Windows-TaskScheduler/Operational" -MaxEvents 10 | Format-List
```

Paste confirmation (event IDs seen, or "nothing logged" if a category fails —
that's useful information either way, log it in DECISIONS.md as a D-nnn if any
category doesn't work as expected):

```
TODO (NK): paste verification output per category
```

## 6. Snapshot and restore (done-when: "a snapshot can be taken and restored reliably")

Once steps 1–5 are done and confirmed working, take a clean baseline snapshot
**before any ledgered scenario or tampering technique ever runs** — this is the
state every experiment run returns to:

```
VBoxManage snapshot "<vm-name>" take "clean-baseline-auditing-confirmed" --description "Fresh install, auditing configured and verified, before any T-phase work"
```

Test restore reliability 3 times (this becomes T-2's "demonstrated at least 3 times"
requirement — doing it here first is a sanity check, not a substitute for T-2):

```
VBoxManage snapshot "<vm-name>" restore "clean-baseline-auditing-confirmed"
```

Boot each time and spot-check (e.g. `systeminfo` matches step 3's recorded output,
`auditpol /get /category:*` matches step 4's recorded output).

```
TODO (NK): 3 restore attempts, pass/fail each, anything that differed
```

## Done-when checklist (copy of the P0-2 row)

- [ ] Build recorded with a command output (step 3)
- [ ] Snapshot can be taken and restored reliably (step 6)
- [ ] Audit settings verified by generating a test event (step 5)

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

Network confirmed isolated (7 Dec 2026): switched to Host-only Adapter after initial
install, guest got `192.168.56.105` with **no default gateway** -- VirtualBox's
standard host-only range, confirmed no path out to the real network/internet.

RAM/disk sizing and VirtualBox version: TODO (NK) -- not recorded during setup;
low priority to backfill (doesn't affect any result), but note it if convenient.

One real setup detour worth keeping as history: the first VirtualBox unattended
install defaulted to **Windows Server 2022 Standard Evaluation (Server Core)** --
command-line only, no GUI/Event Viewer. Rebuilt from scratch picking the
**"(Desktop Experience)"** edition explicitly in VirtualBox's edition dropdown,
which is what's documented below. See DECISIONS.md D-004.

## 3. Record the build (done-when: "Build recorded with a command output")

Inside the guest, once Windows is installed and you're logged in, open PowerShell
as Administrator and run:

```powershell
systeminfo | findstr /B /C:"OS Name" /C:"OS Version" /C:"System Locale" /C:"Time Zone"
[System.Globalization.CultureInfo]::CurrentCulture
Get-Date
```

Raw output (7 Dec 2026):

```
OS Name:                   Microsoft Windows Server 2022 Standard Evaluation
OS Version:                10.0.20348 N/A Build 20348
System Locale:             en-us;English (United States)
Time Zone:                 (UTC+05:30) Chennai, Kolkata, Mumbai, New Delhi
Culture: 1033 en-US English (United States)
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

Confirmed (7 Dec 2026) via `auditpol /get /category:*`, relevant subcategories all
set as intended:

```
Logon/Logoff
  Logon                                   Success and Failure
  Logoff                                  Success and Failure
Detailed Tracking
  Process Creation                        Success and Failure
Account Management
  Security Group Management               Success and Failure
  User Account Management                 Success and Failure
System
  Security System Extension               Success and Failure
Object Access
  Other Object Access Events              Success and Failure
```

(Full category dump available in the commit history / session log if needed --
only the subcategories this project touches are excerpted here to keep the file
readable; everything else uses Windows' own defaults, untouched.)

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

**Confirmed (7 Dec 2026), all 5 categories, real events observed:**

| Category | Event(s) seen | Notes |
| --- | --- | --- |
| Logon | 4624 | First attempts returned only SYSTEM/machine-account logons (type 5) -- not a failure, just which events happened to be most recent in a MaxEvents-limited query. |
| Process creation + command line | 4688, full command line present | Confirmed directly in the first pass. |
| Account management | 4720 (create), 4726 (delete) | Confirmed on `P0test` user. |
| Service install | 7045 | Confirmed on `P0TestSvc`. VirtualBox Guest Additions driver installs showed up as unrelated 7045 noise in the same query window -- harmless, expected on any VM with Guest Additions. |
| Scheduled task | **4698 (create), 4699 (delete) -- Security log, not TaskScheduler/Operational** | Real finding, not a mistake: `Microsoft-Windows-TaskScheduler/Operational` only logs task *execution* by default (event IDs like 100/102/200/201), not registration/deletion -- "All Tasks History" (which would add 106/141 there) is off by default in Windows. Task creation/deletion is instead audited via the Security log under "Other Object Access Events" as 4698/4699. First verification attempt checked the wrong log and got a false negative ("No events were found") before this was caught and corrected. See DECISIONS.md D-005. |

This distinction matters beyond just passing P0-2: if Phase T's ledger or the
disagreement-aware checker ever need to detect scheduled-task-based persistence
or cleanup, the Security log (4698/4699) is the authoritative source, not the
TaskScheduler operational log alone.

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

**Confirmed (7 Dec 2026).** Snapshot `clean-baseline-auditing-confirmed` taken,
then restored 3 times via VirtualBox GUI. All 3 restores: clean boot, no errors,
and `systeminfo` + the relevant `auditpol` categories identical across all 3
rounds and identical to the original baseline recorded above (OS Name/Version/
Locale/Time Zone all exact matches; Logon, Process Creation, User Account
Management, Security System Extension, Other Object Access Events all still
Success and Failure).

## Done-when checklist (copy of the P0-2 row)

- [x] Build recorded with a command output (step 3)
- [x] Snapshot can be taken and restored reliably (step 6) -- 3/3 identical restores
- [x] Audit settings verified by generating a test event (step 5)

**P0-2 is DONE.**

## 7. TRIM pass-through state (Phase C / CF-1 prerequisite check, 19 Dec 2026)

Section 2 above recommended ticking "Solid-state Drive" (the nonrotational flag)
on the SATA controller to get TRIM pass-through to the guest, but this was never
independently confirmed as actually done. Checked directly via:

VBoxManage showvminfo "EVTX-lab" --machinereadable | grep -i nonrotational

Result: storagecontrollername0=SATA, storagecontrollertype0=IntelAhci,
SATA-nonrotational-0-0=off -- the disk has never been marked as an SSD.

This means every result produced by this project to date (all of T-3, T-4, and
every T-5/M-series run through 19 Dec 2026) was run with TRIM pass-through
disabled, without this ever being a deliberate, recorded methodological choice
until now. See DECISIONS.md D-014 for the retroactive-scope implications and the
plan for closing CF-1's TRIM-on condition going forward.

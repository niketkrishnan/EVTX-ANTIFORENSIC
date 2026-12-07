<#
.SYNOPSIS
    Phase T ledger generator. Creates known marker events across the 5 audit
    categories verified in P0-2 (logon, process creation, account management,
    service install, scheduled task), then queries Get-WinEvent immediately
    afterward to record the ground truth -- BEFORE any anti-forensic technique
    runs. See docs/LEDGER_SCHEMA.md for the output format and docs/DESIGN.md
    Section 5.1 for why ground truth comes from here, not from any recovery
    tool's output.

.PARAMETER ScenarioId
    Identifies the experiment scenario (e.g. "wevtutil-cl-baseline"). Does not
    include the technique itself -- this script is technique-agnostic; a
    separate (not-yet-written) script applies the technique afterward.

.PARAMETER RunId
    Unique per repetition. Master doc 5.1 requires each technique be repeated
    at least 3 times from a fresh snapshot -- use e.g. "run-001", "run-002".

.PARAMETER MarkerCount
    How many marker events to generate PER category (not total). Default 3.

.PARAMETER OutputPath
    Where to write the ledger JSON. Defaults to C:\EVTX-Ledger\ on the guest;
    copy it out to the repo's data/ledger/ folder afterward (see Rule 11 --
    this stays local/host-copied, not committed as raw EVTX, but the ledger
    JSON itself is small and fine to commit).

.NOTES
    STATUS: written but UNTESTED -- there is no Windows environment available
    to the Claude session that wrote this. Run it on the actual lab VM and
    report back exactly what happens, including any error, per the project's
    "NK runs everything himself, double-verified" approach. Likely rough edges:
    - `eventcreate` writes to the Application log only and needs a registered
      event source; the script registers one if missing, but if that fails
      (e.g. insufficient privilege despite being Administrator), that's a real
      finding to report, not something to silently work around.
    - Get-WinEvent immediately after eventcreate/other actions: there is no
      documented guarantee of zero latency between an event being written and
      it being queryable. The script retries briefly; if it still doesn't find
      an event, that's logged as a gap in the output, not swallowed.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ScenarioId,

    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [int]$MarkerCount = 3,

    [string]$OutputPath = "C:\EVTX-Ledger",

    [string]$SnapshotName = "clean-baseline-auditing-confirmed"
)

$ErrorActionPreference = "Stop"
$generatorVersion = "Generate-Ledger.ps1 v0.1"
$generatedAtUtc = (Get-Date).ToUniversalTime().ToString("o")

if (-not (Test-Path $OutputPath)) {
    New-Item -ItemType Directory -Path $OutputPath -Force | Out-Null
}

function Get-RecentEventSafe {
    <#
        Wraps Get-WinEvent with a short retry loop, since there's no documented
        guarantee an event is immediately queryable after the action that
        creates it. Returns $null (not an exception) if nothing is found after
        retrying -- the caller logs this as a gap rather than failing the whole run.
    #>
    param(
        [string]$LogName,
        [int[]]$EventId,
        [int]$MaxEvents = 5,
        [int]$RetryCount = 5,
        [int]$RetryDelayMs = 500
    )
    for ($i = 0; $i -lt $RetryCount; $i++) {
        try {
            $events = Get-WinEvent -FilterHashtable @{ LogName = $LogName; Id = $EventId } -MaxEvents $MaxEvents -ErrorAction Stop
            if ($events) { return $events }
        } catch {
            # "No events were found" throws in some PS versions -- treat as "not yet", retry.
        }
        Start-Sleep -Milliseconds $RetryDelayMs
    }
    return $null
}

$preTamperingEvents = [System.Collections.Generic.List[object]]::new()
$gaps = [System.Collections.Generic.List[object]]::new()

function Add-LedgerEntry {
    param(
        [string]$MarkerId,
        [string]$Category,
        [string]$LogName,
        [object]$WinEvent
    )
    if ($null -eq $WinEvent) {
        $gaps.Add([PSCustomObject]@{
            marker_id = $MarkerId
            category  = $Category
            log_name  = $LogName
            note      = "No matching event found by Get-WinEvent after retrying -- NOT silently treated as success."
        })
        return
    }
    $preTamperingEvents.Add([PSCustomObject]@{
        marker_id            = $MarkerId
        category             = $Category
        log_name             = $LogName
        event_id             = $WinEvent.Id
        header_record_id     = $WinEvent.RecordId
        time_created_utc     = $WinEvent.TimeCreated.ToUniversalTime().ToString("o")
        raw_message_excerpt  = ($WinEvent.Message -replace "`r`n", " ").Substring(0, [Math]::Min(200, $WinEvent.Message.Length))
    })
}

# --- Register an event source for process-independent Application-log markers ---
$eventSource = "EVTXLedgerMarker"
if (-not [System.Diagnostics.EventLog]::SourceExists($eventSource)) {
    New-EventLog -LogName Application -Source $eventSource
}

Write-Host "Generating $MarkerCount marker(s) per category for scenario=$ScenarioId run=$RunId ..."

for ($i = 1; $i -le $MarkerCount; $i++) {
    $seq = $i.ToString("D4")
    $markerBase = "$ScenarioId-$RunId-$seq"

    # --- 1. Process creation (4688) ---
    $markerId = "$markerBase-proc"
    cmd.exe /c "echo LEDGER-MARKER-$markerId" | Out-Null
    $evt = Get-RecentEventSafe -LogName "Security" -EventId 4688
    Add-LedgerEntry -MarkerId $markerId -Category "process_creation" -LogName "Security" -WinEvent ($evt | Select-Object -First 1)

    # --- 2. Account management (4720 create / 4726 delete) ---
    $markerId = "$markerBase-acct"
    $userName = "LedgerTest-$seq"
    net user $userName "TempPass123!" /add | Out-Null
    $createEvt = Get-RecentEventSafe -LogName "Security" -EventId 4720
    Add-LedgerEntry -MarkerId "$markerId-create" -Category "account_management" -LogName "Security" -WinEvent ($createEvt | Select-Object -First 1)
    net user $userName /delete | Out-Null
    $deleteEvt = Get-RecentEventSafe -LogName "Security" -EventId 4726
    Add-LedgerEntry -MarkerId "$markerId-delete" -Category "account_management" -LogName "Security" -WinEvent ($deleteEvt | Select-Object -First 1)

    # --- 3. Service install (7045) ---
    $markerId = "$markerBase-svc"
    $svcName = "LedgerSvc$seq"
    sc.exe create $svcName binPath= "C:\Windows\System32\svchost.exe" start= demand | Out-Null
    $evt = Get-RecentEventSafe -LogName "System" -EventId 7045
    Add-LedgerEntry -MarkerId $markerId -Category "service_install" -LogName "System" -WinEvent ($evt | Select-Object -First 1)
    sc.exe delete $svcName | Out-Null

    # --- 4. Scheduled task (4698 create / 4699 delete -- Security log, per D-005) ---
    $markerId = "$markerBase-task"
    $taskName = "LedgerTask$seq"
    schtasks /create /tn $taskName /tr "cmd.exe" /sc once /st 23:59 /ru SYSTEM | Out-Null
    $createEvt = Get-RecentEventSafe -LogName "Security" -EventId 4698
    Add-LedgerEntry -MarkerId "$markerId-create" -Category "scheduled_task" -LogName "Security" -WinEvent ($createEvt | Select-Object -First 1)
    schtasks /delete /tn $taskName /f | Out-Null
    $deleteEvt = Get-RecentEventSafe -LogName "Security" -EventId 4699
    Add-LedgerEntry -MarkerId "$markerId-delete" -Category "scheduled_task" -LogName "Security" -WinEvent ($deleteEvt | Select-Object -First 1)

    # --- 5. Logon (4624) -- cannot force a fresh interactive logon from inside a
    # running session without logging the operator out, which would break the
    # rest of this script. Capture whatever the most recent 4624 is instead and
    # flag this honestly rather than pretend it's a marker we controlled.
    $markerId = "$markerBase-logon"
    $evt = Get-RecentEventSafe -LogName "Security" -EventId 4624 -MaxEvents 1
    Add-LedgerEntry -MarkerId $markerId -Category "logon" -LogName "Security" -WinEvent $evt
}

# --- Environment capture ---
$os = Get-CimInstance Win32_OperatingSystem
$tz = (Get-TimeZone).Id

$ledger = [PSCustomObject]@{
    scenario_id      = $ScenarioId
    run_id           = $RunId
    generated_at_utc = $generatedAtUtc
    environment      = [PSCustomObject]@{
        os_name        = $os.Caption
        os_version     = $os.Version
        system_locale  = (Get-WinSystemLocale).Name
        time_zone      = $tz
        snapshot_name  = $SnapshotName
    }
    disk_config          = [PSCustomObject]@{
        disk_type               = "virtual (VirtualBox VDI, SATA, SSD-emulated)"
        trim_state              = $null
        disk_image_hash_before  = $null
        disk_image_hash_after   = $null
    }
    technique                   = $null
    pre_tampering_events        = $preTamperingEvents
    gaps                        = $gaps
    m_post_tampering_event_count = 0
    tool_versions = [PSCustomObject]@{
        generator_script_version = $generatorVersion
        note = "recovery tool versions filled in by the technique-runner script, not here"
    }
}

$outFile = Join-Path $OutputPath "ledger_$($ScenarioId)_$($RunId).json"
$ledger | ConvertTo-Json -Depth 10 | Out-File -FilePath $outFile -Encoding utf8

Write-Host "Wrote $($preTamperingEvents.Count) ledger entries, $($gaps.Count) gaps, to $outFile"
if ($gaps.Count -gt 0) {
    Write-Warning "Some markers had no matching event found -- see the 'gaps' array in the output. This is real data, report it, don't ignore it."
}

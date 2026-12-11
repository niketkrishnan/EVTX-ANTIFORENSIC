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
    Where to write the ledger JSON. Defaults to Z:\EVTX-Ledger\ (the shared
    folder, not the guest's own C:\ disk, so output survives a snapshot
    restore -- see TASKLOG T-4 for why this matters) on the guest;
    copy it out to the repo's data/ledger/ folder afterward (see Rule 11 --
    this stays local/host-copied, not committed as raw EVTX, but the ledger
    JSON itself is small and fine to commit).

.NOTES
    v0.2 (7 Dec 2026): v0.1's event-matching was WRONG -- it accepted the
    first Get-WinEvent result for a given LogName+EventId regardless of
    whether it was actually caused by this script's own action. On the VM's
    first real test run, this silently returned stale events baked into the
    snapshot from earlier manual P0-2 verification (e.g. a service-install
    marker returned "P0TestSvc" from hours earlier, not the "LedgerSvc0001"
    this run actually created), with the script reporting "0 gaps" the whole
    time. See docs/DECISIONS.md D-006 for the full root-cause.

    Fix: before each action, record the current max RecordId for that
    LogName+EventId combination. After the action, only accept an event that
    is BOTH newer (higher RecordId) than that baseline AND contains the
    specific unique marker text this run generated (username, service name,
    task name, or the LEDGER-MARKER-<id> string embedded in the process
    command line). An event matching on ID alone is not enough evidence it's
    ours -- Windows generates background events of these same types
    constantly (scheduled housekeeping tasks, unrelated process creation).

    STATUS: v0.2 is also UNTESTED on real Windows -- there is no Windows
    environment available to the Claude session that wrote this. Please run
    it and report back exactly what happens, including the full output JSON,
    before this is trusted. In particular check: does "gaps" stay empty, and
    this time does every entry's raw_message_excerpt actually contain the
    expected Ledger* name or LEDGER-MARKER- string?
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ScenarioId,

    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [int]$MarkerCount = 3,

    [string]$OutputPath = "Z:\EVTX-Ledger",

    [string]$SnapshotName = "clean-baseline-auditing-confirmed"
)

$ErrorActionPreference = "Stop"
$generatorVersion = "Generate-Ledger.ps1 v0.2"
$generatedAtUtc = (Get-Date).ToUniversalTime().ToString("o")

if (-not (Test-Path $OutputPath)) {
    New-Item -ItemType Directory -Path $OutputPath -Force | Out-Null
}

function Get-CurrentMaxRecordId {
    <#
        Current highest RecordId for this LogName+EventId combination, BEFORE
        we act. -1 if none exist yet (first time this ID has ever occurred).
        This is the baseline v0.2 compares against -- any event we accept
        later must have a RecordId strictly greater than this.
    #>
    param(
        [string]$LogName,
        [int[]]$EventId
    )
    try {
        $e = Get-WinEvent -FilterHashtable @{ LogName = $LogName; Id = $EventId } -MaxEvents 1 -ErrorAction Stop
        if ($e) { return $e.RecordId }
    } catch {
        # No matching event has ever occurred on this system -- fine, baseline is -1.
    }
    return -1
}

function Get-FreshMarkerEvent {
    <#
        Only accepts an event that is BOTH newer than $AfterRecordId AND whose
        Message contains $ContentMustMatch (a literal substring -- our marker
        names/strings are plain text, not patterns needing escaping). Retries
        briefly since there's no documented guarantee of zero latency between
        an event being written and it being queryable. Returns $null (not an
        exception, and NOT a stale fallback) if nothing matching is found
        after retrying -- the caller logs this as a real gap.
    #>
    param(
        [string]$LogName,
        [int[]]$EventId,
        [long]$AfterRecordId,
        [string]$ContentMustMatch,
        [int]$MaxEvents = 30,
        [int]$RetryCount = 10,
        [int]$RetryDelayMs = 500
    )
    for ($i = 0; $i -lt $RetryCount; $i++) {
        $events = $null
        try {
            $events = Get-WinEvent -FilterHashtable @{ LogName = $LogName; Id = $EventId } -MaxEvents $MaxEvents -ErrorAction Stop
        } catch {
            # "No events found" throws in some PS versions -- treat as "not yet", retry.
        }
        if ($events) {
            $candidates = $events | Where-Object { $_.RecordId -gt $AfterRecordId }
            if ($ContentMustMatch) {
                $candidates = $candidates | Where-Object { $_.Message -like "*$ContentMustMatch*" }
            }
            if ($candidates) {
                return ($candidates | Sort-Object RecordId -Descending | Select-Object -First 1)
            }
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
        [object]$WinEvent,
        [string]$ExpectedContent = $null
    )
    if ($null -eq $WinEvent) {
        $gaps.Add([PSCustomObject]@{
            marker_id        = $MarkerId
            category         = $Category
            log_name         = $LogName
            expected_content = $ExpectedContent
            note             = "No event found that was both newer than our baseline RecordId and contained the expected marker text. Real gap -- do not assume success."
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

    # --- 1. Process creation (4688) -- unique marker is the echoed string itself ---
    $markerId = "$markerBase-proc"
    $markerToken = "LEDGER-MARKER-$markerId"
    $baseline = Get-CurrentMaxRecordId -LogName "Security" -EventId 4688
    cmd.exe /c "echo $markerToken" | Out-Null
    $evt = Get-FreshMarkerEvent -LogName "Security" -EventId 4688 -AfterRecordId $baseline -ContentMustMatch $markerToken
    Add-LedgerEntry -MarkerId $markerId -Category "process_creation" -LogName "Security" -WinEvent $evt -ExpectedContent $markerToken

    # --- 2. Account management (4720 create / 4726 delete) ---
    $userName = "LedgerTest$seq"  # SAM account name limit is 20 chars -- keep this short
    $baseline = Get-CurrentMaxRecordId -LogName "Security" -EventId 4720
    net user $userName "TempPass123!" /add | Out-Null
    $createEvt = Get-FreshMarkerEvent -LogName "Security" -EventId 4720 -AfterRecordId $baseline -ContentMustMatch $userName
    Add-LedgerEntry -MarkerId "$markerBase-acct-create" -Category "account_management" -LogName "Security" -WinEvent $createEvt -ExpectedContent $userName

    $baseline = Get-CurrentMaxRecordId -LogName "Security" -EventId 4726
    net user $userName /delete | Out-Null
    $deleteEvt = Get-FreshMarkerEvent -LogName "Security" -EventId 4726 -AfterRecordId $baseline -ContentMustMatch $userName
    Add-LedgerEntry -MarkerId "$markerBase-acct-delete" -Category "account_management" -LogName "Security" -WinEvent $deleteEvt -ExpectedContent $userName

    # --- 3. Service install (7045) ---
    $svcName = "LedgerSvc$seq-$RunId"
    $baseline = Get-CurrentMaxRecordId -LogName "System" -EventId 7045
    sc.exe create $svcName binPath= "C:\Windows\System32\svchost.exe" start= demand | Out-Null
    $evt = Get-FreshMarkerEvent -LogName "System" -EventId 7045 -AfterRecordId $baseline -ContentMustMatch $svcName
    Add-LedgerEntry -MarkerId "$markerBase-svc" -Category "service_install" -LogName "System" -WinEvent $evt -ExpectedContent $svcName
    sc.exe delete $svcName | Out-Null

    # --- 4. Scheduled task (4698 create / 4699 delete -- Security log, per D-005) ---
    $taskName = "LedgerTask$seq-$RunId"
    $baseline = Get-CurrentMaxRecordId -LogName "Security" -EventId 4698
    schtasks /create /tn $taskName /tr "cmd.exe" /sc once /st 23:59 /ru SYSTEM | Out-Null
    $createEvt = Get-FreshMarkerEvent -LogName "Security" -EventId 4698 -AfterRecordId $baseline -ContentMustMatch $taskName
    Add-LedgerEntry -MarkerId "$markerBase-task-create" -Category "scheduled_task" -LogName "Security" -WinEvent $createEvt -ExpectedContent $taskName

    $baseline = Get-CurrentMaxRecordId -LogName "Security" -EventId 4699
    schtasks /delete /tn $taskName /f | Out-Null
    $deleteEvt = Get-FreshMarkerEvent -LogName "Security" -EventId 4699 -AfterRecordId $baseline -ContentMustMatch $taskName
    Add-LedgerEntry -MarkerId "$markerBase-task-delete" -Category "scheduled_task" -LogName "Security" -WinEvent $deleteEvt -ExpectedContent $taskName

    # --- 5. Logon (4624) -- cannot force a fresh interactive logon from inside a
    # running session without logging the operator out, which would break the
    # rest of this script. Capture whatever the most recent 4624 is instead and
    # say so honestly -- this is NOT a marker we caused, just the most recent
    # logon at the time this script ran. No content-match is possible here.
    $markerId = "$markerBase-logon"
    $evt = $null
    try {
        $evt = Get-WinEvent -FilterHashtable @{ LogName = "Security"; Id = 4624 } -MaxEvents 1 -ErrorAction Stop
    } catch {}
    Add-LedgerEntry -MarkerId $markerId -Category "logon" -LogName "Security" -WinEvent $evt -ExpectedContent "(none -- not a caused event, see script notes)"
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
    Write-Warning "Some markers had no matching FRESH event found -- see the 'gaps' array in the output. This is real data, report it, don't ignore it."
}

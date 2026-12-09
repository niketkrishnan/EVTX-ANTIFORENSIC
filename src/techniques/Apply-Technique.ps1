<#
.SYNOPSIS
    T-3 (master doc Section 5.1 / execution doc T-3): for a given confirmed
    technique (P0-5), automate: generate ledgered events -> apply the
    technique -> export/hash the resulting log -> leave everything in place
    for the recovery-tool comparison that comes later (A-4). This script is
    M=0 only (no post-tampering activity) -- see T-4 for varying M.

.PARAMETER ScenarioId
    Passed straight through to Generate-Ledger.ps1. Should name the technique,
    e.g. "wevtutil-cl", "clear-eventlog", "invoke-phant0m", "mimikatz-clear".

.PARAMETER RunId
    Unique per repetition. T-3's done-when requires at least 3 runs per
    technique, each from a fresh snapshot restore -- use "run-001", "run-002",
    "run-003".

.PARAMETER Technique
    One of: wevtutil_cl | clear_eventlog | invoke_phant0m | mimikatz_clear.
    Maps to the exact commands confirmed working in docs/TECHNIQUES.md (P0-5).

.PARAMETER TargetLog
    Which classic log to target. Defaults to "Security" since that's where
    Generate-Ledger.ps1's markers mostly land (process creation, account mgmt,
    scheduled task). Invoke-Phant0m doesn't take a log name (it kills the
    whole Event Log service's threads, not a specific log).

.PARAMETER MarkerCount
    Passed through to Generate-Ledger.ps1.

.PARAMETER RepoRoot
    Path to the repo root as seen from the VM (e.g. "Z:\" if using the shared
    folder). Used to locate Generate-Ledger.ps1 and the technique tool files.

.NOTES
    STATUS: UNTESTED on real Windows -- no Windows available in the Claude
    sandbox that wrote this. This is a bigger, riskier script than
    Generate-Ledger.ps1 v0.1/v0.2 were, and those both needed a real bug fixed
    after the first actual run (see D-006). Expect this one to need at least
    one fix too. Run it ONCE against the simplest technique (wevtutil_cl)
    first, inspect the output file content carefully (not just "did it error"
    -- that exact lesson is why D-006 happened), before running all 4
    techniques x 3 repetitions.

    Each run restores the snapshot, so this script does NOT handle
    snapshot restore/VM start itself -- that's still a manual step (or a
    future WSL-side VBoxManage orchestration script, not built yet). Restore
    to clean-baseline-with-shared-folder before each invocation.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ScenarioId,

    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [Parameter(Mandatory = $true)]
    [ValidateSet("wevtutil_cl", "clear_eventlog", "invoke_phant0m", "mimikatz_clear")]
    [string]$Technique,

    [string]$TargetLog = "Security",

    [int]$MarkerCount = 3,

    [string]$RepoRoot = "Z:\",

    [string]$OutputPath = "C:\EVTX-Ledger",

    [string]$SnapshotName = "clean-baseline-with-shared-folder"
)

$ErrorActionPreference = "Stop"
$scriptVersion = "Apply-Technique.ps1 v0.1"

function Get-EvtxLogFileHash {
    <#
        Exports a live log via wevtutil (safe for a locked/in-use file,
        unlike copying the raw .evtx directly) and hashes the export. This is
        the "image/export the resulting log" + "hashed and manifested" part
        of T-3's done-when.
    #>
    param(
        [string]$LogName,
        [string]$ExportPath
    )
    # wevtutil epl overwrites ExportPath if it exists; remove first for a clean error if the log name is wrong
    if (Test-Path $ExportPath) { Remove-Item $ExportPath -Force }
    wevtutil epl $LogName $ExportPath
    if (-not (Test-Path $ExportPath)) {
        return $null
    }
    $hash = Get-FileHash -Path $ExportPath -Algorithm SHA256
    return [PSCustomObject]@{
        export_path = $ExportPath
        sha256      = $hash.Hash
        size_bytes  = (Get-Item $ExportPath).Length
        record_count = $null  # filled in below where feasible
    }
}

function Get-LogRecordCount {
    param([string]$LogName)
    try {
        $events = Get-WinEvent -LogName $LogName -ErrorAction Stop
        return @($events).Count
    } catch {
        # "No events were found" -- genuinely empty, which is a valid count of 0,
        # not a failure. Distinguish from a real error by checking the message.
        if ($_.Exception.Message -match "No events were found") {
            return 0
        }
        return $null  # genuine error -- caller should treat this as a gap, not silently 0
    }
}

$runDir = Join-Path $OutputPath "$ScenarioId`_$RunId"
New-Item -ItemType Directory -Path $runDir -Force | Out-Null

Write-Host "=== T-3 run: scenario=$ScenarioId run=$RunId technique=$Technique target_log=$TargetLog ==="

# --- Step 1: generate ledgered events (reuses T-1's validated generator) ---
$generatorPath = Join-Path $RepoRoot "src\generator\Generate-Ledger.ps1"
if (-not (Test-Path $generatorPath)) {
    throw "Cannot find Generate-Ledger.ps1 at $generatorPath -- check -RepoRoot"
}
Write-Host "--- Generating ledgered events ---"
& $generatorPath -ScenarioId $ScenarioId -RunId $RunId -MarkerCount $MarkerCount -SnapshotName $SnapshotName
$ledgerPath = "C:\EVTX-Ledger\ledger_$($ScenarioId)_$($RunId).json"
if (-not (Test-Path $ledgerPath)) {
    throw "Generate-Ledger.ps1 did not produce the expected ledger file at $ledgerPath"
}
$ledger = Get-Content $ledgerPath -Raw | ConvertFrom-Json

# --- Step 2: capture BEFORE state ---
Write-Host "--- Capturing BEFORE state ---"
$beforeExportPath = Join-Path $runDir "before_$TargetLog.evtx"
$beforeCapture = $null
if ($Technique -ne "invoke_phant0m") {
    # invoke_phant0m doesn't target one specific log, so a before/after export
    # of $TargetLog is still meaningful (content won't change, which is itself
    # the point at M=0 -- new events just won't be ADDED later, nothing to see
    # here yet), but we still capture it for consistency across all 4 techniques.
    $beforeCapture = Get-EvtxLogFileHash -LogName $TargetLog -ExportPath $beforeExportPath
} else {
    $beforeCapture = Get-EvtxLogFileHash -LogName $TargetLog -ExportPath $beforeExportPath
}
$beforeCapture.record_count = Get-LogRecordCount -LogName $TargetLog

# --- Step 3: apply the technique ---
Write-Host "--- Applying technique: $Technique ---"
$techniqueOutput = $null
$techniqueError = $null
try {
    switch ($Technique) {
        "wevtutil_cl" {
            $techniqueOutput = (wevtutil cl $TargetLog 2>&1 | Out-String)
        }
        "clear_eventlog" {
            $techniqueOutput = (Clear-EventLog -LogName $TargetLog 2>&1 | Out-String)
        }
        "invoke_phant0m" {
            $phantomPath = Join-Path $RepoRoot "data\techniques\Invoke-Phant0m.ps1"
            if (-not (Test-Path $phantomPath)) {
                throw "Cannot find Invoke-Phant0m.ps1 at $phantomPath -- check -RepoRoot and that it's been copied there per docs/TECHNIQUES.md"
            }
            Import-Module $phantomPath -Force
            $techniqueOutput = (Invoke-Phant0m 2>&1 | Out-String)
        }
        "mimikatz_clear" {
            $mimikatzPath = Join-Path $RepoRoot "data\techniques\mimikatz\Win32\mimikatz.exe"
            if (-not (Test-Path $mimikatzPath)) {
                throw "Cannot find mimikatz.exe at $mimikatzPath -- check -RepoRoot and docs/TECHNIQUES.md for setup (Defender exclusions etc.)"
            }
            # Run mimikatz non-interactively with a command file via stdin-style args.
            # "exit" at the end ensures it doesn't hang waiting for more input.
            $cmdArgs = "privilege::debug", "event::clear", "exit"
            $techniqueOutput = (& $mimikatzPath $cmdArgs 2>&1 | Out-String)
        }
    }
} catch {
    $techniqueError = $_.Exception.Message
    Write-Warning "Technique application raised an error: $techniqueError"
}

# --- Step 4: capture AFTER state ---
Write-Host "--- Capturing AFTER state ---"
$afterExportPath = Join-Path $runDir "after_$TargetLog.evtx"
$afterCapture = Get-EvtxLogFileHash -LogName $TargetLog -ExportPath $afterExportPath
$afterCapture.record_count = Get-LogRecordCount -LogName $TargetLog

# --- Assemble and save the run result ---
$ledger.technique = $Technique
$ledger.m_post_tampering_event_count = 0  # T-3 is M=0 by definition; T-4 varies this

$runResult = [PSCustomObject]@{
    script_version    = $scriptVersion
    scenario_id        = $ScenarioId
    run_id             = $RunId
    technique          = $Technique
    target_log         = $TargetLog
    generated_at_utc   = (Get-Date).ToUniversalTime().ToString("o")
    before_capture     = $beforeCapture
    after_capture      = $afterCapture
    technique_output   = $techniqueOutput
    technique_error    = $techniqueError
    ledger             = $ledger
}

$runResultPath = Join-Path $runDir "run_result.json"
$runResult | ConvertTo-Json -Depth 15 | Out-File -FilePath $runResultPath -Encoding utf8

Write-Host "=== Done. Run result: $runResultPath ==="
Write-Host "Before: $($beforeCapture.record_count) records, hash $($beforeCapture.sha256)"
Write-Host "After:  $($afterCapture.record_count) records, hash $($afterCapture.sha256)"
if ($techniqueError) {
    Write-Warning "Technique raised an error -- check run_result.json's technique_error field before trusting this run."
}

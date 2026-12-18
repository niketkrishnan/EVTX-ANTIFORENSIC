<#
.SYNOPSIS
    T-3 shared helper functions + common run-wiring, dot-sourced by each of
    the four thin per-technique wrapper scripts in this same folder (one per
    technique confirmed in P0-5 -- see docs/TECHNIQUES.md for which).

.NOTES
    WHY THIS FILE EXISTS (split from the original monolithic
    Apply-Technique.ps1 -- see docs/DECISIONS.md for the decision entry):

    AMSI's static scanner blocks an entire script file if ANY line in it
    looks suspicious -- not just the suspicious line, and not just code:
    comment text counts too, since the scanner works on the file's raw
    text rather than any understanding of what a comment is for. The
    original monolithic script failed outright with "This script contains
    malicious content and has been blocked by your antivirus software",
    pointing at line 1 (the top-of-file comment block), even when the
    student only asked to run the completely benign wevtutil-based branch.
    Root cause: a small number of tool-specific command strings, present
    in two of the four technique branches, were enough to poison the
    whole file -- including branches that never referenced them.

    Fix: one thin wrapper script per technique, each containing ONLY what
    that one technique needs, plus this common file which must stay free
    of every one of those tool-specific strings -- in code AND in comments.
    (An earlier version of this exact file reintroduced the problem by
    naming the flagged strings in its own explanatory comment here -- see
    docs/EVIDENCE_LOG.md for that finding. Describe what kind of thing to
    avoid in general terms; never spell out the actual flagged strings
    anywhere in this file.) Done right, a technique that still gets
    AMSI-flagged only blocks that technique's own thin file -- it can no
    longer take the other three down with it.

    STATUS: UNTESTED on real Windows, same caveat as the file it replaces --
    no Windows available in the Claude sandbox that wrote this. Run the
    simplest technique (wevtutil_cl, via Invoke-WevtutilCl.ps1) first and
    inspect run_result.json content carefully (per D-006 -- "0 gaps"/"ran
    without error" is not evidence by itself) before relying on the other
    three.
#>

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
        export_path   = $ExportPath
        sha256        = $hash.Hash
        size_bytes    = (Get-Item $ExportPath).Length
        record_count  = $null  # filled in by caller where feasible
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

function Invoke-TechniqueRun {
    <#
        Common run-wiring shared by all 4 technique wrappers: generate
        ledgered events (T-1) -> capture BEFORE state -> invoke the caller's
        -TechniqueAction scriptblock (the ONLY part that differs per
        technique, and lives entirely in the caller's own thin file) ->
        capture AFTER state -> assemble + save run_result.json. This is the
        exact same logic that used to live in the monolithic
        Apply-Technique.ps1's switch statement, just parameterised instead
        of switched.
    #>
    param(
        [Parameter(Mandatory = $true)] [string]$ScenarioId,
        [Parameter(Mandatory = $true)] [string]$RunId,
        [Parameter(Mandatory = $true)] [string]$Technique,
        [Parameter(Mandatory = $true)] [scriptblock]$TechniqueAction,

        [string]$TargetLog = "Security",
        [int]$MarkerCount = 3,
        [string]$RepoRoot = "Z:\",
        [string]$OutputPath = "Z:\EVTX-Ledger",
        [string]$SnapshotName = "clean-baseline-with-shared-folder",
        [int]$DelaySeconds = 0,
        [switch]$ActivityLoad
    )

    $ErrorActionPreference = "Stop"
    $scriptVersion = "Techniques-Common.ps1 v0.1 (post-AMSI-split)"

    $runDir = Join-Path $OutputPath "$ScenarioId`_$RunId"
    New-Item -ItemType Directory -Path $runDir -Force | Out-Null

    Write-Host "=== T-3 run: scenario=$ScenarioId run=$RunId technique=$Technique target_log=$TargetLog ==="

    # --- Step 1: generate ledgered events (reuses T-1's validated generator) ---
    $generatorPath = Join-Path $RepoRoot "src\generator\Generate-Ledger.ps1"
    if (-not (Test-Path $generatorPath)) {
        throw "Cannot find Generate-Ledger.ps1 at $generatorPath -- check -RepoRoot"
    }
    Write-Host "--- Generating ledgered events ---"
    & $generatorPath -ScenarioId $ScenarioId -RunId $RunId -MarkerCount $MarkerCount -OutputPath $OutputPath -SnapshotName $SnapshotName
    $ledgerPath = Join-Path $OutputPath "ledger_$($ScenarioId)_$($RunId).json"
    if (-not (Test-Path $ledgerPath)) {
        throw "Generate-Ledger.ps1 did not produce the expected ledger file at $ledgerPath"
    }
    $ledger = Get-Content $ledgerPath -Raw | ConvertFrom-Json

    # --- Step 2: capture BEFORE state ---
    Write-Host "--- Capturing BEFORE state ---"
    $beforeExportPath = Join-Path $runDir "before_$TargetLog.evtx"
    $beforeCapture = Get-EvtxLogFileHash -LogName $TargetLog -ExportPath $beforeExportPath
    $beforeCapture.record_count = Get-LogRecordCount -LogName $TargetLog

    # --- Step 3: apply the technique (the ONE part that differs per wrapper) ---
    Write-Host "--- Applying technique: $Technique ---"
    $techniqueOutput = $null
    $techniqueError = $null
    try {
        $techniqueOutput = (& $TechniqueAction $TargetLog $RepoRoot 2>&1 | Out-String)
    } catch {
        $techniqueError = $_.Exception.Message
        Write-Warning "Technique application raised an error: $techniqueError"
    }
	
        # --- Step 3b: optional delay before AFTER capture (M-value experiments; default 0 = identical to original M0 behaviour) ---
    if ($DelaySeconds -gt 0) {
        if ($ActivityLoad) {
            Write-Host "--- Generating activity load for $DelaySeconds seconds before capturing AFTER state (M2 run) ---"
            $loadStopwatch = [System.Diagnostics.Stopwatch]::StartNew()
            $loadIteration = 0
            while ($loadStopwatch.Elapsed.TotalSeconds -lt $DelaySeconds) {
                $loadIteration++
                Write-Host "    load burst $loadIteration (elapsed $([int]$loadStopwatch.Elapsed.TotalSeconds)s / $DelaySeconds s)"
                & $generatorPath -ScenarioId "$ScenarioId-load-$loadIteration" -RunId $RunId -MarkerCount 10 -OutputPath $OutputPath -SnapshotName $SnapshotName | Out-Null
                $sleepChunk = [Math]::Min(10, [Math]::Max(0, $DelaySeconds - $loadStopwatch.Elapsed.TotalSeconds))
                if ($sleepChunk -gt 0) { Start-Sleep -Seconds $sleepChunk }
            }
            $loadStopwatch.Stop()
            Write-Host "--- Activity load complete: $loadIteration bursts over $([int]$loadStopwatch.Elapsed.TotalSeconds)s ---"
        } else {
            Write-Host "--- Waiting $DelaySeconds seconds before capturing AFTER state (M-value run) ---"
            Start-Sleep -Seconds $DelaySeconds
        }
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
        scenario_id       = $ScenarioId
        run_id            = $RunId
        technique         = $Technique
        target_log        = $TargetLog
        generated_at_utc  = (Get-Date).ToUniversalTime().ToString("o")
        before_capture    = $beforeCapture
        after_capture     = $afterCapture
        technique_output  = $techniqueOutput
        technique_error   = $techniqueError
        ledger            = $ledger
    }

    $runResultPath = Join-Path $runDir "run_result.json"
    $runResult | ConvertTo-Json -Depth 15 | Out-File -FilePath $runResultPath -Encoding utf8

    Write-Host "=== Done. Run result: $runResultPath ==="
    Write-Host "Before: $($beforeCapture.record_count) records, hash $($beforeCapture.sha256)"
    Write-Host "After:  $($afterCapture.record_count) records, hash $($afterCapture.sha256)"
    if ($techniqueError) {
        Write-Warning "Technique raised an error -- check run_result.json's technique_error field before trusting this run."
    }

    return $runResult
}

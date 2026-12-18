<#
.SYNOPSIS
    T-3, technique 3 of 4: Invoke-Phant0m (kills the Event Log service's
    logging threads while leaving the service itself showing "Running" --
    see docs/TECHNIQUES.md for the lab-verified marker test proving this).
    Thin wrapper -- shared logic lives in Techniques-Common.ps1.

    Named Invoke-Phant0mTechnique.ps1 (not Invoke-Phant0m.ps1) to avoid
    colliding with the actual Invoke-Phant0m.ps1 module file this script
    imports from data\techniques\.

.PARAMETER ScenarioId / RunId / TargetLog / MarkerCount / RepoRoot / OutputPath / SnapshotName
    Same meaning as the original Apply-Technique.ps1. TargetLog is still
    captured before/after for consistency across all 4 techniques, even
    though Invoke-Phant0m itself doesn't target one specific log -- it kills
    the whole Event Log service's logging threads (docs/TECHNIQUES.md).

.NOTES
    STATUS: UNTESTED on real Windows via this wrapper specifically -- the
    technique itself was already confirmed working directly on the lab VM
    in P0-5 (docs/TECHNIQUES.md, E-004), including the genuine marker-based
    verification that it actually stops logging rather than just reporting
    success. What's untested here is the wiring into the shared
    before/after/ledger run harness. Run Invoke-WevtutilCl.ps1 and
    Invoke-ClearEventLog.ps1 first.

    This file's own name and the module it imports may still trip AMSI on
    their own (that risk is inherent to the technique, not fixable by
    renaming) -- but per the split, that can now only block THIS file, not
    the other three techniques.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ScenarioId,

    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [string]$TargetLog = "Security",

    [int]$MarkerCount = 3,

    [int]$DelaySeconds = 0,

    [string]$RepoRoot = "Z:\",

    [string]$OutputPath = "Z:\EVTX-Ledger",

    [string]$SnapshotName = "clean-baseline-with-shared-folder",

    [switch]$ActivityLoad
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Techniques-Common.ps1")

$action = {
    param($TargetLog, $RepoRoot)
    $phantomPath = Join-Path $RepoRoot "data\techniques\Invoke-Phant0m.ps1"
    if (-not (Test-Path $phantomPath)) {
        throw "Cannot find Invoke-Phant0m.ps1 at $phantomPath -- check -RepoRoot and that it's been copied there per docs/TECHNIQUES.md"
    }
    Import-Module $phantomPath -Force
    Invoke-Phant0m
}

Invoke-TechniqueRun -ScenarioId $ScenarioId -RunId $RunId -Technique "invoke_phant0m" `
    -TechniqueAction $action -TargetLog $TargetLog -MarkerCount $MarkerCount `
    -RepoRoot $RepoRoot -OutputPath $OutputPath -SnapshotName $SnapshotName `
    -DelaySeconds $DelaySeconds -ActivityLoad:$ActivityLoad

if ($DelaySeconds -gt 0 -and -not $ActivityLoad) {
    Write-Host "--- Post-delay persistence check: re-running Generate-Ledger.ps1 to test if logging has recovered ---"
    $generatorPath = Join-Path $RepoRoot "src\generator\Generate-Ledger.ps1"
    & $generatorPath -ScenarioId "$ScenarioId-postcheck" -RunId $RunId -MarkerCount 1 -OutputPath $OutputPath -SnapshotName $SnapshotName
} elseif ($DelaySeconds -gt 0 -and $ActivityLoad) {
    Write-Host "--- ActivityLoad run: persistence already probed continuously via the load bursts in Techniques-Common.ps1 -- check each ledger_$ScenarioId-load-*.json's gaps array ---"
}
<#
.SYNOPSIS
    T-3, technique 1 of 4: `wevtutil cl` (built-in log clear). Thin wrapper --
    all shared logic (ledger generation, before/after capture, run_result.json)
    lives in Techniques-Common.ps1. See that file's header for why this is
    split into 4 files instead of 1.

    This file contains nothing beyond the single built-in command it runs --
    should never be an AMSI concern on its own.

.PARAMETER ScenarioId / RunId / TargetLog / MarkerCount / RepoRoot / OutputPath / SnapshotName
    Same meaning as the original Apply-Technique.ps1 -- see master doc
    Section 5.1 / execution doc T-3, and docs/TECHNIQUES.md for this
    technique's lab confirmation (P0-5).

.NOTES
    STATUS: UNTESTED on real Windows (no Windows in the Claude sandbox).
    Run this ONE first -- it's the simplest of the 4 -- before the other
    three. Inspect run_result.json content, not just "did it error" (D-006).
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
    wevtutil cl $TargetLog
}
Invoke-TechniqueRun -ScenarioId $ScenarioId -RunId $RunId -Technique "wevtutil_cl" `
    -TechniqueAction $action -TargetLog $TargetLog -MarkerCount $MarkerCount `
    -RepoRoot $RepoRoot -OutputPath $OutputPath -SnapshotName $SnapshotName `
    -DelaySeconds $DelaySeconds -ActivityLoad:$ActivityLoad

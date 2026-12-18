<#
.SYNOPSIS
    T-3, technique 2 of 4: PowerShell `Clear-EventLog` (built-in). Thin
    wrapper -- shared logic lives in Techniques-Common.ps1 (see its header).

    Classic logs only (Application/System/Security) -- that's a real
    limitation of this cmdlet, not a bug in this wrapper, if ever pointed at
    a newer channel-based log (docs/TECHNIQUES.md).

.PARAMETER ScenarioId / RunId / TargetLog / MarkerCount / RepoRoot / OutputPath / SnapshotName
    Same meaning as the original Apply-Technique.ps1.

.NOTES
    STATUS: UNTESTED on real Windows. Run Invoke-WevtutilCl.ps1 first.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ScenarioId,

    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [string]$TargetLog = "Security",

    [int]$MarkerCount = 3,

    [string]$RepoRoot = "Z:\",

    [string]$OutputPath = "Z:\EVTX-Ledger",

    [string]$SnapshotName = "clean-baseline-with-shared-folder",

    [int]$DelaySeconds = 0,

    [switch]$ActivityLoad
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "Techniques-Common.ps1")

$action = {
    param($TargetLog, $RepoRoot)
    Clear-EventLog -LogName $TargetLog
}

Invoke-TechniqueRun -ScenarioId $ScenarioId -RunId $RunId -Technique "clear_eventlog" `
    -TechniqueAction $action -TargetLog $TargetLog -MarkerCount $MarkerCount `
    -RepoRoot $RepoRoot -OutputPath $OutputPath -SnapshotName $SnapshotName -DelaySeconds $DelaySeconds -ActivityLoad:$ActivityLoad
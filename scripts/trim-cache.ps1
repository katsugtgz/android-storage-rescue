<#
.SYNOPSIS
Safely inspect Android /data storage usage and flush rebuildable app caches via ADB.

.DESCRIPTION
Runs in DRY-RUN mode by default (read-only df -h /data check).
Pass -Execute to invoke `adb shell pm trim-caches 999999999999` and report before/after storage usage.
Never wipes app data, logins, photos, or user files.
#>
[CmdletBinding()]
param(
    [switch]$Execute,
    [string]$Serial = "",
    [string]$TargetBytes = "999999999999"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
    Write-Error "adb not found in PATH. Install Android Platform Tools first."
    exit 1
}

$adbBase = @()
if ($Serial) {
    $adbBase = @("-s", $Serial)
}

$devicesOut = & adb devices
$authorized = @($devicesOut | Where-Object { $_ -match "^\S+\s+device$" })
if ($authorized.Count -eq 0) {
    Write-Error "No authorized ADB device connected. Enable USB Debugging and accept the RSA prompt on your phone."
    exit 1
}

function Get-DataUsageLine {
    $dfOut = & adb @adbBase shell df -h /data 2>&1
    $line = ($dfOut | Where-Object { $_ -match "\s+/data\s*$" } | Select-Object -Last 1)
    if (-not $line) {
        $line = ($dfOut | Select-Object -Last 1)
    }
    return [string]$line
}

$before = Get-DataUsageLine
Write-Output "[BEFORE] $before"

if (-not $Execute) {
    Write-Output "[DRY-RUN] No changes made. Re-run with -Execute to run: adb shell pm trim-caches $TargetBytes"
    exit 0
}

Write-Output "[RUN] Executing: adb shell pm trim-caches $TargetBytes"
$trimResult = & adb @adbBase shell pm trim-caches $TargetBytes 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Error "pm trim-caches failed: $trimResult"
    exit 1
}
if ($trimResult) {
    Write-Output "[ADB] $trimResult"
}

$after = Get-DataUsageLine
Write-Output "[AFTER]  $after"
Write-Output "[DONE] App logins and user files were not touched."

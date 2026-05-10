<#
.SYNOPSIS
  Wrapper for review-package.py (EXE/MSI/extension triage bundle).

.DESCRIPTION
  Loads tools/.env into the process environment (if present), then runs
  review-package.py with the same intent as the Bash wrapper.

  Requires Python 3.11+ on PATH (3.12+ recommended); tries python3, python, then py -3.

.PARAMETER Path
  Path to .exe, .msi, .zip/.crx extension package, or unpacked extension directory.

.PARAMETER Type
  auto | windows_binary | extension

.EXAMPLE
  .\review-package.ps1 -Path C:\pkgs\agent.msi -Vendor "Speedwagon Foundation" -Product "Regional Survey Appliance" -Version 1.2.3

.EXAMPLE
  .\review-package.ps1 -Path C:\ext\app.zip -Type extension -Out C:\out\review1
#>

#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Path,

    [string]$Vendor,
    [string]$Product,
    [string]$Version,

    [ValidateSet('auto', 'windows_binary', 'extension')]
    [string]$Type = 'auto',

    [string]$Out,
    [switch]$NoVt,
    [switch]$NoSigning
)

$ErrorActionPreference = 'Stop'
$ToolsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnvFile  = Join-Path $ToolsDir '.env'

if (Test-Path -LiteralPath $EnvFile) {
    Get-Content -LiteralPath $EnvFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -match '^\s*#' -or $line -eq '') { return }
        $eq = $line.IndexOf('=')
        if ($eq -lt 1) { return }
        $key = $line.Substring(0, $eq).Trim()
        $val = $line.Substring($eq + 1).Trim().Trim('"').Trim("'")
        if ([string]::IsNullOrEmpty($key)) { return }
        $existing = [Environment]::GetEnvironmentVariable($key, 'Process')
        if ([string]::IsNullOrEmpty($existing)) {
            [Environment]::SetEnvironmentVariable($key, $val, 'Process')
        }
    }
}

$PyScript = Join-Path $ToolsDir 'review-package.py'
if (-not (Test-Path -LiteralPath $PyScript)) {
    Write-Error "review-package.py not found next to this script: $PyScript"
    exit 2
}

$forward = [System.Collections.Generic.List[string]]::new()
$forward.Add('--path')
$forward.Add((Resolve-Path -LiteralPath $Path).Path)
$forward.Add('--type')
$forward.Add($Type)

if ($Vendor)  { $forward.Add('--vendor');  $forward.Add($Vendor) }
if ($Product) { $forward.Add('--product'); $forward.Add($Product) }
if ($Version) { $forward.Add('--version'); $forward.Add($Version) }
if ($Out)     { $forward.Add('--out');     $forward.Add($Out) }
if ($NoVt)    { $forward.Add('--no-vt') }
if ($NoSigning) { $forward.Add('--no-signing') }

$pythonExe = $null
$usePyDash3 = $false
foreach ($name in @('python3.13', 'python3.12', 'python3.11', 'python3', 'python', 'py')) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) {
        $pythonExe = $cmd.Source
        if ($cmd.Name -eq 'py.exe') { $usePyDash3 = $true }
        break
    }
}

if (-not $pythonExe) {
    Write-Error 'Python 3.11+ not found on PATH (tried python3.13, python3.12, python3.11, python3, python, py). Install Python or use the full path.'
    exit 9009
}

if ($usePyDash3) {
    & $pythonExe -3 $PyScript @forward
} else {
    & $pythonExe $PyScript @forward
}
exit $LASTEXITCODE

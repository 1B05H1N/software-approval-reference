<#
.SYNOPSIS
  Capture SHA-256 and provenance metadata for an artifact.

.DESCRIPTION
  Output is YAML for easy paste into the IS Review Record.

.EXAMPLE
  .\compute-hash.ps1 -Path .\installer.exe -Url https://vendor.example.com/dl/installer.exe
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Path,

    [Parameter(Position = 1)]
    [string]$Url = "not-recorded"
)

if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
    Write-Error "file not found: $Path"
    exit 66
}

$file    = Get-Item -LiteralPath $Path
$hash    = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower()
$analyst = "$env:USERDOMAIN\$env:USERNAME"
$host    = $env:COMPUTERNAME
$whenUtc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")

@"
provenance:
  file: "$($file.FullName)"
  size_bytes: $($file.Length)
  sha256: "$hash"
  download_url: "$Url"
  analyst: "$analyst"
  host: "$host"
  captured_at_utc: "$whenUtc"
"@

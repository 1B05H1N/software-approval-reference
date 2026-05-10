<#
.SYNOPSIS
  Authenticode signature verification for a Windows binary or installer.

.DESCRIPTION
  Wraps Get-AuthenticodeSignature and signtool.exe (when available).
  Output is YAML for the IS Review Record.

.EXAMPLE
  .\verify-signing.ps1 -Path .\installer.exe
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Path
)

if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
    Write-Error "file not found: $Path"
    exit 66
}

$whenUtc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$sig     = Get-AuthenticodeSignature -LiteralPath $Path

$cert      = $sig.SignerCertificate
$subject   = if ($cert) { $cert.Subject }   else { "unknown" }
$issuer    = if ($cert) { $cert.Issuer }    else { "unknown" }
$serial    = if ($cert) { $cert.SerialNumber } else { "unknown" }
$thumbprint= if ($cert) { $cert.Thumbprint } else { "unknown" }
$notBefore = if ($cert) { $cert.NotBefore.ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ") } else { "unknown" }
$notAfter  = if ($cert) { $cert.NotAfter.ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ") } else { "unknown" }
$status    = $sig.Status
$timestamp = if ($sig.TimeStamperCertificate) { "yes" } else { "no" }

# signtool detail (optional - present in Windows SDK).
$signtool = Get-Command signtool.exe -ErrorAction SilentlyContinue
$signtoolOutput = "signtool.exe not found on PATH"
if ($signtool) {
    $signtoolOutput = (& $signtool.Source verify /pa /v $Path 2>&1) -join "`n"
}

@"
signing:
  target: "$Path"
  platform: "windows"
  captured_at_utc: "$whenUtc"
  status: "$status"
  subject: "$subject"
  issuer: "$issuer"
  serial: "$serial"
  thumbprint: "$thumbprint"
  validity_start_utc: "$notBefore"
  validity_end_utc: "$notAfter"
  timestamped: "$timestamp"
  signtool_raw: |
$( ($signtoolOutput -split "`n") | ForEach-Object { "    $_" } | Out-String )
"@

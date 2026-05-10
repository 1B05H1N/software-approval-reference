<#
.SYNOPSIS
  Pull Intune detected apps and Entra service principals via Microsoft Graph.

.DESCRIPTION
  Two output CSVs aligned to the canonical inventory schema used by
  normalize-inventory.py:
    - intune-detected-apps-<timestamp>.csv
    - entra-service-principals-<timestamp>.csv

  Requires the Microsoft.Graph PowerShell module:
      Install-Module Microsoft.Graph -Scope CurrentUser

  Permissions required (delegated or app):
    - DeviceManagementApps.Read.All  (Intune detected apps)
    - Application.Read.All           (Entra service principals)
    - DelegatedPermissionGrant.Read.All (optional; OAuth grants)

.EXAMPLE
  Connect-MgGraph -Scopes "DeviceManagementApps.Read.All","Application.Read.All"
  .\intune-entra-export.ps1 -OutDir .\out
#>

[CmdletBinding()]
param(
    [string]$OutDir = "."
)

if (-not (Get-Module -ListAvailable -Name Microsoft.Graph)) {
    Write-Error "Microsoft.Graph module not installed. Run: Install-Module Microsoft.Graph -Scope CurrentUser"
    exit 69
}

if (-not (Get-MgContext)) {
    Write-Error "Not connected to Graph. Run: Connect-MgGraph -Scopes 'DeviceManagementApps.Read.All','Application.Read.All'"
    exit 70
}

if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir | Out-Null
}

$timestamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")

# ---------- Intune detected apps ----------
Write-Host "Pulling Intune detected apps..."
$intuneCsv = Join-Path $OutDir "intune-detected-apps-$timestamp.csv"
$intuneRows = @()

$uri = "https://graph.microsoft.com/beta/deviceManagement/detectedApps?`$top=999"
do {
    $page = Invoke-MgGraphRequest -Method GET -Uri $uri
    foreach ($app in $page.value) {
        # detectedApps does not list per-device; expand managedDevices for that
        $intuneRows += [pscustomobject]@{
            deviceId    = ""
            deviceName  = ""
            osPlatform  = $app.platform
            publisher   = $app.publisher
            displayName = $app.displayName
            version     = $app.version
            sizeInByte  = $app.sizeInByte
            deviceCount = $app.deviceCount
        }
    }
    $uri = $page.'@odata.nextLink'
} while ($uri)

$intuneRows | Export-Csv -Path $intuneCsv -NoTypeInformation
Write-Host "  -> $intuneCsv ($($intuneRows.Count) rows)"

# ---------- Entra service principals ----------
Write-Host "Pulling Entra service principals (enterprise applications)..."
$entraCsv = Join-Path $OutDir "entra-service-principals-$timestamp.csv"
$entraRows = @()

$uri = 'https://graph.microsoft.com/v1.0/servicePrincipals?$select=id,appId,displayName,publisherName,servicePrincipalType,signInAudience,tags,appOwnerOrganizationId&$top=999'
do {
    $page = Invoke-MgGraphRequest -Method GET -Uri $uri
    foreach ($sp in $page.value) {
        $entraRows += [pscustomobject]@{
            id                    = $sp.id
            appId                 = $sp.appId
            displayName           = $sp.displayName
            publisherName         = $sp.publisherName
            servicePrincipalType  = $sp.servicePrincipalType
            signInAudience        = $sp.signInAudience
            appOwnerOrgId         = $sp.appOwnerOrganizationId
            tags                  = ($sp.tags -join ";")
        }
    }
    $uri = $page.'@odata.nextLink'
} while ($uri)

$entraRows | Export-Csv -Path $entraCsv -NoTypeInformation
Write-Host "  -> $entraCsv ($($entraRows.Count) rows)"

Write-Host ""
Write-Host "Next steps:"
Write-Host "  python normalize-inventory.py --source intune --in $intuneCsv --out canonical-intune.csv"
Write-Host "  python normalize-inventory.py --source entra  --in $entraCsv  --out canonical-entra.csv"

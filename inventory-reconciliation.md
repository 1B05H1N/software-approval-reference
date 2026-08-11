# Inventory Reconciliation Across Endpoint and Identity Tools

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Goal

One **golden inventory table** per month with disposition for every distinct (publisher, product, version) running in the environment, reconciled against the configuration management database. Closes the "incomplete software inventory" finding that shows up in nearly every FFIEC-style examination of a mid-size organization.

The cadence:

- **Monthly**: full reconciliation cycle and attestation.
- **Weekly**: triage of Red items found mid-cycle.
- **Quarterly**: program metrics to CISO and Risk Committee.

---

## Source systems

The reference treats six systems as the canonical set. Substitute equivalents in your stack - what matters is that endpoint inventory, mobile inventory, and IdP enterprise-app inventory are all covered.

| Source | Coverage | Authoritative for | Owner | Export method |
|---|---|---|---|---|
| [CrowdStrike Falcon](https://www.crowdstrike.com/) | Windows / macOS / Linux endpoints | Running processes, observed binaries, hashes (where collected) | SOC engineering | Falcon Discover or [Falcon API](https://falcon.us-2.crowdstrike.com/documentation/page/a2a7fc0e/crowdstrike-oauth2-based-apis); CSV export |
| [Microsoft Defender for Endpoint](https://learn.microsoft.com/en-us/defender-endpoint/) | Windows endpoints (and supported macOS/Linux) | Installed software inventory (`DeviceTvmSoftwareInventory`) | Endpoint engineering | [Microsoft 365 Defender Advanced Hunting](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-overview) |
| [endpoint inventory tool (for example KACE)](https://www.quest.com/kace/) | Windows / macOS endpoints | Installed software, asset ownership | IT operations | KACE inventory report |
| [Lookout](https://www.lookout.com/) | iOS / Android | Mobile app inventory and threat posture | Mobile / endpoint engineering | Lookout console export |
| [MDM (for example Microsoft Intune)](https://learn.microsoft.com/en-us/mem/intune/) | Windows / macOS / iOS / Android | Managed apps (Win32 LOB, store, mobile), compliance | Endpoint engineering | [MDM vendor reports](https://learn.microsoft.com/en-us/mem/intune/fundamentals/reports) or [Microsoft Graph](https://learn.microsoft.com/en-us/graph/api/overview) |
| [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/) | Cloud / SaaS | Enterprise applications, service principals, OAuth consent | IAM | [Microsoft Graph](https://learn.microsoft.com/en-us/graph/api/overview) `/servicePrincipals`, `/oauth2PermissionGrants`, `/appRoleAssignments` |

Coverage map: every managed asset must report into at least one endpoint source. An asset missing from all endpoint sources is itself a finding - the asset, not just its software.

---

## Canonical schema

Normalize all exports into one table (CSV or warehouse).

| Column | Type | Notes |
|---|---|---|
| `record_id` | string | UUID per row |
| `source_system` | string | EDR, MDM, mobile, and identity exports |
| `asset_id` | string | Source-system asset identifier |
| `asset_name` | string |  |
| `asset_owner` | string | From asset directory or MDM where available |
| `platform` | string | Windows / macOS / Linux / iOS / Android / Cloud |
| `publisher` | string | Normalized (lowercased, suffixes stripped) |
| `product` | string | Normalized |
| `version` | string | Original |
| `version_normalized` | string | Semantic where parseable |
| `hash_sha256` | string | When source provides it |
| `install_path` | string |  |
| `install_date` | date | When available |
| `last_seen` | date |  |
| `category` | string | Application / Extension / Driver / Agent / Mobile / Script / Container / Firmware / SaaS-OAuth |
| `entra_app_id` | string | When source = Entra |
| `extension_id` | string | When category = Extension |
| `inventory_record_id` | string | Joined from the approved inventory register |
| `tier_assigned` | string | T1 - T4 |
| `triage_status` | string | Green / Yellow / Red |
| `disposition` | string | Approved / Pending review / Remove / Exception |
| `ticket_id` | string | Authoritative-system ticket link |

A reference normalization helper is at [`tools/normalize-inventory.py`](tools/normalize-inventory.py). It accepts CSVs from each source with declared column mappings and emits the canonical schema.

---

## Reference query / export snippets

### Microsoft Defender for Endpoint - Advanced Hunting

```kusto
DeviceTvmSoftwareInventory
| where OSPlatform in ("Windows10","Windows11","Server2019","Server2022")
| project DeviceId, DeviceName, OSPlatform, SoftwareVendor, SoftwareName, SoftwareVersion, EndOfSupportStatus
| sort by DeviceName, SoftwareVendor, SoftwareName
```

Export the result to CSV from the Advanced Hunting blade.

### MDM (for example Microsoft Intune) - discovered apps via Graph

```bash
# Requires an app registration with DeviceManagementApps.Read.All
GET https://graph.microsoft.com/beta/deviceManagement/detectedApps?$top=999
```

Page through with `@odata.nextLink`. A reference helper is at [`tools/intune-entra-export.ps1`](tools/intune-entra-export.ps1).

### Microsoft Entra ID - enterprise applications via Graph

```bash
# Service principals
GET https://graph.microsoft.com/v1.0/servicePrincipals?$select=id,appId,displayName,publisherName,servicePrincipalType,signInAudience,tags

# OAuth permission grants (delegated)
GET https://graph.microsoft.com/v1.0/oauth2PermissionGrants

# App role assignments (application permissions)
GET https://graph.microsoft.com/v1.0/servicePrincipals/{id}/appRoleAssignments
```

Filter for `servicePrincipalType eq 'Application'` and exclude Microsoft's own first-party tenants when scoping the SaaS view.

### CrowdStrike Falcon - application inventory

Falcon Discover exposes installed application inventory through the [Discover API](https://falcon.us-2.crowdstrike.com/documentation/) and through CSV exports from the console. Export per host group with the columns: `aid`, `host_name`, `vendor`, `product`, `version`, `installed_on`, `last_seen`.

### Lookout - mobile app inventory

Lookout exposes mobile app inventory per tenant in the console (Inventory -> Apps). Export columns: `device_id`, `user`, `os`, `package_id`, `app_name`, `version`, `risk_classification`.

### endpoint inventory tool (for example KACE) - software inventory

Use the built-in software report (Inventory -> Software -> Reports) and export to CSV with columns: `machine_name`, `assigned_user`, `publisher`, `display_name`, `display_version`, `install_date`.

---

## Monthly playbook

### Step 1 - Extract (Day 1 - 3)

Each owner pulls their export and uploads to the agreed shared location with naming `inventory_<source>_<YYYYMMDD>.csv`.

### Step 2 - Normalize and dedupe (Day 4 - 5)

1. Apply column mapping to the canonical schema.
2. Publisher normalization rules (codify in script):
   - Lowercase.
   - Strip `, inc.`, `, llc`, `corp.`, `corporation`, `gmbh`, `ltd.`, `co.,`.
   - Replace common aliases (e.g., `microsoft corporation` -> `microsoft`).
3. Product normalization: lowercase, strip embedded version suffixes, strip architecture suffixes (`(x64)`, `(x86)`).
4. Version normalization: parse to semantic when possible; otherwise keep original and mark `version_normalized` null.
5. Dedupe within source by (`asset_id`, `publisher`, `product`, `version`).
6. Cross-source merge: group by (`publisher`, `product`, `version_normalized`) for rollups; keep per-asset rows for triage.

### Step 3 - Enrich (Day 6)

1. Left-join the canonical table to inventory records by (`publisher`, `product`, `version_normalized`); record `inventory_record_id` and `inventory_status`.
2. Map (`publisher`, `product`, `category`) to a Catalog ID where possible; assign `tier_assigned` from the catalog.
3. Auto-flag categories that always require review:
   - `Extension`, `Driver`, `Agent` -> minimum T3 unless the catalog assigns higher.
   - `SaaS-OAuth` with delegated or application permissions to Mail, Files, Directory, or Customer data -> T3.
   - Unsigned binaries (when CrowdStrike or MDE flag) -> T4.

A reference helper that performs the join and tier assignment: [`tools/reconcile-inventory.py`](tools/reconcile-inventory.py).

Example:

```bash
python3 tools/reconcile-inventory.py --inventory canonical.csv \
  --approved-register approved-register-export.csv --out reconciled.csv
```

The approved-register CSV must include columns such as `publisher`, `product`, `inventory_record_id`, and `approved_versions` (see script docstring).

### Step 4 - Triage and route (Day 7 - 9)

| State | Definition | Action |
|---|---|---|
| Green | inventory-matched, version within approved policy, catalog T1/T2, no new KEV CVE | No action; recorded in attestation |
| Yellow | inventory-matched but version drift outside policy, or new KEV CVE in approved version, or T3+ approved item with new behavior | Open delta-review ticket; SLA 10 business days |
| Red | Not in approved inventory register, not in catalog allowlist, on internal denylist, on Microsoft Vulnerable Driver Blocklist, on LOLDrivers, delisted extension, or unsigned binary | Open urgent ticket and apply containment per next section |

Open tickets are linked back to the canonical row by `record_id`. Existing tickets for the same (`publisher`, `product`, `version`) are updated rather than duplicated.

### Step 5 - Sign-off (Day 10)

The inventory steward (IT) prepares the monthly attestation:

- Total assets covered.
- Counts of Green / Yellow / Red.
- Aging of open Yellow / Red items (> 30 / 60 / 90 days).
- New approvals through the workflow this cycle.
- Decommissions this cycle.
- Inventory integrity rate (Green / Total).

The IS oversight reviewer signs off. CISO acknowledges quarterly. Risk Committee reviews quarterly summary.

The attestation is stored in the authoritative system with retention per the records schedule.

---

## Containment of Red items per source

### CrowdStrike Falcon

- Use [Real Time Response (RTR)](https://falcon.us-2.crowdstrike.com/documentation/page/r10b6f2c4/real-time-response-and-network-containment) or Falcon prevention policy to block execution by hash for the affected SHA-256.
- Apply [IOC Management](https://falcon.us-2.crowdstrike.com/documentation/page/a2a7fc0e/crowdstrike-oauth2-based-apis#ioc-management) entries for high-risk binaries.
- Coordinate with SOC for any active campaign indicators.

### Microsoft Defender for Endpoint

- Add SHA-256 to [MDE indicators](https://learn.microsoft.com/en-us/defender-endpoint/manage-indicators) with action `Block and remediate` for confirmed malicious or `Warn` while investigating.
- Apply [Attack Surface Reduction (ASR)](https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction) rules where applicable.

### endpoint inventory tool (for example KACE)

- Use Software Distribution to push uninstall package to affected assets.
- Update asset labels in your inventory tool to flag the asset for follow-up.

### Lookout

- Apply the appropriate threat policy (block / restrict access via the MDM integration).
- For unmanaged or BYOD scope, route to the mobile administrator for user contact.

### MDM (for example Microsoft Intune)

- Remove the discovered app from required-install policies.
- For managed Win32 apps, push uninstall via MDM.
- For mobile, remove the app and revoke the app protection policy.

### Microsoft Entra ID

- For risky enterprise applications: revoke OAuth consent grants, disable the service principal, and notify the consenting users.
- Use [`oauth2PermissionGrants`](https://learn.microsoft.com/en-us/graph/api/oauth2permissiongrant-delete) and [`appRoleAssignments`](https://learn.microsoft.com/en-us/graph/api/serviceprincipal-delete-approleassignedto) to identify the scope of consent before revocation.
- Coordinate with IAM on conditional access updates if required.

---

## What this catches

The reconciliation discovers:

- Drift between what is installed and what the approved inventory register shows.
- Approved software running on assets that should not have it.
- Unapproved software that slipped past the workflow.
- Vulnerable driver loads that the workflow missed.
- OAuth-consented SaaS that nobody routed through TPRM.

It does not catch what your endpoint sources do not see. Coverage gaps in the endpoint sources themselves are the prerequisite to make this work - that is why the coverage-map check belongs in the runbook.

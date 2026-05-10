# Inventory record fields (template)

> **Note:** Example content only. Field names are illustrative - align to **your** inventory tool. See [DISCLAIMER.md](../DISCLAIMER.md).

---

```
Approved software inventory record

Record ID:
Status: pending review / approved / decommissioned

Product
  Vendor legal name:
  Product name:
  Version:                                     Version family:
  Subtype: [App | Extension | Driver | Agent | Mobile | Script |
            Container | Firmware | SaaS | 3P-Furnished |
            AI-Integrated | Self-Hosted-Model]

Identity
  SHA-256 of installer (or "N/A - link-only SaaS"):
  Signing thumbprint (or "N/A"):
  Extension ID + version (if extension):
  Container image digest (if image):
  Entra appId (if SaaS):

Ownership
  Business owner:
  Cost center:
  Technical owner:

Approval
  IS reviewer:                       Decision date:
  Risk tier:                         Approver:
  TPRM determination reference:
  IS Review Record reference:
  SecOps Review Record reference:

Lifecycle
  Deployment method: endpoint management platform / browser policy /
                     manual / vendor-pushed
  Allowlist scope: extension ID + version / certificate thumbprint /
                   hash / package
  Pilot ring date:                   Broad-fleet date:
  EOL / EOS date:
  Next reassessment date:
  Decommission task placeholder:

Operational metadata
  Criticality (BIA tier):
  Data class touched:
  Network egress required: Y/N
  Admin rights required: Y/N
  Kernel/driver component: Y/N
  AI/LLM-integrated: Y/N
  Notes:

Audit
  Created:                           By:
  Last reviewed:                     By:
  Last reassessed:                   By:
```

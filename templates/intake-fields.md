# Intake Fields (Template)

> **Note:** Example field list only. Map to **your** authoritative intake channel. See [DISCLAIMER.md](../DISCLAIMER.md).

---

## Required fields (all subtypes)

| Field | Type | Validation |
|---|---|---|
| Requester | User reference | Auto-populated |
| Business owner | User reference | Must be different from requester for elevated tiers |
| Cost center | String | Org-defined regex |
| Subtype | Choice | Application, Browser Extension, Driver, Persistent Agent, Mobile App, Script Package, Container Image, Firmware, IdP Enterprise App, Third-Party Furnished, AI-Integrated, Self-Hosted Model |
| Catalog ID | Reference | One per request |
| Vendor legal name | String | Must match Legal entity record where TPRM in scope |
| Product name | String | Free text |
| Version | String | Specific (no "latest"); semantic preferred |
| Source URL | URL | Must be vendor-controlled domain |
| Platform | Choice | Windows / macOS / Linux / iOS / Android / Browser / Cloud / Container |
| User count and scope | Number + free text | Drives tier floor |
| Data classification touched | Choice | Public / Internal / Confidential / Restricted |
| Admin rights required | Boolean |  |
| Network egress required | Boolean |  |
| Kernel/driver component | Boolean |  |
| AI/LLM-integrated | Boolean | Triggers AI-specific addendum |
| Business justification | Long string |  |
| Target deployment date | Date |  |

## Conditional fields

| Field | Required when | Notes |
|---|---|---|
| Installer attachment | Subtype not store-distributed | File upload |
| SHA-256 of installer | Installer attached | 64 hex characters |
| Browser extension ID | Subtype = Browser Extension | 32-character ID |
| Store URL | Subtype = Browser Extension or Mobile App | URL |
| IdP enterprise application ID | Subtype = IdP Enterprise App | UUID / GUID |
| Container image digest | Subtype = Container Image | sha256:... |
| Existing TPRM record | Vendor previously reviewed | Auto-lookup |
| Contract attached | Any commercial trigger applies | Attachment |
| Click-through terms accepted | Free SaaS or trial | Triggers Legal review when true |
| Model provider(s) | AI/LLM-integrated true | Free text |
| Model deployment region | AI/LLM-integrated true | Free text |
| Training-data use | AI/LLM-integrated true | Boolean + free text |
| Retention policy | AI/LLM-integrated true | Free text |

## Pre-checks the system runs on submit

1. SHA-256 lookup against internal denylist and prior-review knowledge base.
2. CISA KEV and NIST NVD search on product + version.
3. Driver subtype: Microsoft Vulnerable Driver Blocklist + LOLDrivers cross-check by file name and signing identity.
4. Browser extension subtype: store status check.
5. IdP Enterprise App subtype: Microsoft Graph (or equivalent IdP API) appId existence check.

Auto-reject conditions:

- Hash on internal denylist.
- Driver on the vulnerable driver blocklist.
- Extension delisted from store.

## Tasks the system generates

| Task | Owner | Required attachments |
|---|---|---|
| IS provenance and signing | IS AppSec | Signing transcript, hash record |
| IS reputation and KEV/NVD | IS AppSec | Lookup notes |
| IS static triage | IS AppSec | Static analysis notes (tier-dependent) |
| IS sandbox | IS AppSec | Sandbox PDFs (standard + admin where applicable) |
| IS Review Record | IS AppSec | Completed record |
| threat and detection review verdict | security operations lead | SecOps record |
| TPRM determination | TPRM officer | Cited matrix row |
| TPRM review (if in scope) | TPRM officer | TPRM file or link |
| inventory determination | inventory owner | Cited matrix row |
| inventory record registration (if in scope) | inventory owner | CI link |
| IT compatibility / packaging | IT engineering | Package reference |
| Legal review | Legal | Contract reference |
| CISO approval | CISO | Memo |
| Decision consolidation | IS Manager | Final decision package |
| AI/LLM addendum (if applicable) | IS AppSec | Data flow diagram, model provider DPA |
```

## State machine

`Draft → Submitted → Pre-checks → In Review (parallel tasks) → Awaiting Decisions → Approved to Deploy | Denied | Hold | Cancelled → Deployed → Operational → Reassessment Due → Decommissioned`

Transition rules:

- `In Review → Awaiting Decisions` only when all generated tasks are Closed Complete with attachments.
- `Awaiting Decisions → Approved to Deploy` requires the named approver per Standard to digitally sign off.
- Any **Deny** verdict on a required task forces overall `Denied` unless an exception is filed.
- Reassessment task auto-generated `Annual` upon transition to `Operational`, plus event-triggered tasks per Standard.

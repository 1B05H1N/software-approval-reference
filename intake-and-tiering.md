# Intake and Risk Tiering

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why intake quality determines program quality

The single highest-impact control in the entire workflow is the intake form. If the form does not collect the right data, the reviewer wastes hours chasing the requester, the reviewer guesses, or the request is approved without the inputs needed to make a defensible decision. Reject incomplete intakes automatically.

---

## Required intake fields

| Field | Type | Required | Notes |
|---|---|---|---|
| Requester | User | Yes | Auto-populated |
| Business owner | User | Yes | Approves the request |
| Cost center | String | Yes | Used for chargeback and BIA mapping |
| Subtype | Choice | Yes | Application, Browser Extension, Driver, Persistent Agent, Mobile App, Script Package, Container Image, Firmware, IdP Enterprise App, Third-Party Furnished |
| Catalog ID | Reference | Yes | One per request - see [Catalog](catalog-template.md) |
| Vendor legal name | String | Yes | Match Legal entity name |
| Product name | String | Yes |  |
| Version | String | Yes | Specific; never "latest" |
| Source URL | URL | Yes | Vendor-controlled domain |
| Installer attachment or link | Attachment / URL | Conditional | Required when not store-distributed |
| SHA-256 of installer | String (64 hex) | Conditional | Required when installer attached |
| Platform | Choice | Yes | Windows / macOS / Linux / iOS / Android / Browser / Cloud / Container |
| User count and scope | Number + String | Yes | Drives tier floor |
| Data classification touched | Choice | Yes | Public / Internal / Confidential / Restricted |
| Admin rights required | Boolean | Yes |  |
| Network egress required | Boolean | Yes |  |
| Kernel/driver component | Boolean | Yes |  |
| Browser extension ID | String | Conditional | Required for Browser Extension |
| Store URL | URL | Conditional | Required for Browser Extension or Mobile App |
| IdP enterprise application ID | String | Conditional | Required for IdP Enterprise App |
| Existing TPRM record | Reference | Conditional | Auto-lookup |
| Business justification | Long string | Yes |  |
| Target deployment date | Date | Yes |  |
| Contract attached | Attachment | Conditional | Required when any commercial trigger applies |
| Click-through terms accepted | Boolean | Conditional | Triggers Legal review when true |
| AI/LLM-integrated | Boolean | Yes | Triggers AI-specific review - see [AI and LLM considerations](ai-llm-considerations.md) |

The intake form should validate fields server-side. The "AI/LLM-integrated" field is the newest addition and is described in the AI/LLM document; it is mandatory because most modern SaaS now embeds an LLM somewhere in the workflow.

---

## Pre-checks the system should run automatically

These run on submit, before any human starts work. They are cheap, they catch obvious mistakes, and they keep analysts from spending real time on items that should be auto-rejected.

1. SHA-256 lookup against an internal denylist and prior-review knowledge base.
2. CISA KEV catalog search on the product name and version.
3. NIST NVD search on the product name and version.
4. Driver subtype: cross-check the [Microsoft Vulnerable Driver Blocklist](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules) and [LOLDrivers](https://www.loldrivers.io/) by file name and signing identity.
5. Browser extension subtype: confirm the extension is currently listed in the official store.
6. IdP Enterprise App subtype: query Microsoft Graph for `appId` existence, publisher, and consent state.
7. Auto-reject conditions: hash on the internal denylist; driver on the vulnerable driver blocklist; extension delisted from the store.

A reference Python helper for KEV/NVD lookup is in [`tools/kev-nvd-lookup.py`](tools/kev-nvd-lookup.py).

---

## Risk tiering

Tiering keeps the workflow practical. A T1 request closes in an hour; a T4 request can take a week. Without tiering you either over-review T1 (and create a backlog) or under-review T4 (and create risk).

| Tier | Description | IS depth |
|---|---|---|
| T1 | Major vendor, signed, prior approval family, minor or patch version | Signing + hash + KEV/NVD + single sandbox run + short record |
| T2 | New vendor or new major version | Above + second sandbox run (admin context) + static triage |
| T3 | Extension, driver, agent, kernel, broad data access | Above + full IOC extraction + mandatory deeper threat and detection review scrutiny |
| T4 | Critical, unsigned, anomalous behavior, or AI/LLM with sensitive data flow | Above + reverse engineering triggers, executive security approval path |

The tier floor is the highest individual risk factor in the matrix below. A "major vendor" item with `Restricted` data class is not T1 - it is T3 minimum because of the data class.

### Risk rating matrix

| Factor | Low | Medium | High | Critical |
|---|---|---|---|---|
| Privilege | Standard user | Admin install only | Persistent admin | Kernel / SYSTEM |
| Data class | Public | Internal | Confidential | Restricted / NPI / PCI |
| Network egress | None | Vendor-only | Multiple known | Uncategorized / dynamic |
| Vendor maturity | Tier 1 enterprise | Tier 2 mid-market | Tier 3 small | Unknown / individual |
| Code signing | EV, established | OV, established | Self-signed in test | Unsigned |
| Sandbox findings | Clean | Minor | Concerning | Malicious-like |
| User base | Single team | Department | Enterprise | Privileged users (admins, execs, devs) |
| AI/LLM data flow | None | Public-data only | Internal data | Customer or restricted data |

---

## Time budgets per tier

These are realistic for a single competent analyst working in your environment, not vendor-marketing-deck numbers.

| Tier | IS effort | Wall-clock (with threat and detection review + TPRM + inventory program) |
|---|---|---|
| T1 | 1 - 2 hours | 5 - 7 business days |
| T2 | 4 - 6 hours | 10 - 12 business days |
| T3 | 1 - 2 days | 12 - 20 business days |
| T4 | 2 - 5 days, may include reverse engineering | 20 - 30 business days |

Track wall-clock SLA adherence by tier in the dashboard. If T1 routinely takes 12 days, the workflow is broken - usually because TPRM or inventory lanes are not running in parallel, or because reviewers are batching work.

---

## Single deployment authority

One named role owns the move from "all lanes complete" to "Approved to Deploy." Without this, requests stall while three groups assume someone else will close out the ticket. Recommended owner: the IS Manager who owns the Decision Consolidation task. Whatever you choose, write it down.

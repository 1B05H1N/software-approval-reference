# TPRM and inventory gates

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Default rule

- **Approved software inventory registration** (a record in your configuration management or application inventory system) is mandatory for any software that is **deployed or managed** on organizational systems or **executes** with access to data or networks. That includes agents, drivers, and extensions with site access.
- **TPRM (Third-Party Risk Management)** is mandatory when the relationship is a **third party that creates risk** to customers or to the organization through access, processing, storage, or resilience dependency. Money changing hands is one trigger; it is not the only trigger.

The tightest practical phrasing: if a contract, a binding click-through, NPI/PI, or vendor-side software persistence is in play, TPRM gates. If anything installs or persists, inventory registers.

---

## TPRM trigger conditions

Any one of these triggers the TPRM gate.

| Trigger ID | Category | Condition | Authoritative basis |
|---|---|---|---|
| T-001 | Commercial | Paid subscription or license fee | [Interagency TPRM 2023](https://www.federalreserve.gov/newsevents/pressreleases/files/bcreg20230606a1.pdf); FFIEC Outsourcing |
| T-002 | Commercial | Order form or master agreement signed | Interagency TPRM 2023 |
| T-003 | Commercial | Reseller or marketplace purchase | Interagency TPRM 2023 |
| T-004 | Legal | Click-through EULA or terms of service binding the organization | [GLBA Safeguards 16 CFR 314](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314); [CCPA/CPRA](https://oag.ca.gov/privacy/ccpa) |
| T-005 | Legal | Data Processing Agreement or addendum | GLBA Safeguards; CCPA/CPRA service-provider obligations |
| T-006 | Legal | Subprocessors or fourth parties named | Interagency TPRM 2023 |
| T-007 | Data | Vendor accesses or stores NPI / customer PI | GLBA Safeguards; [CalFIPA](https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=FIN&division=1.2.); CCPA/CPRA; [Cal Civ Code 1798.81.5](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.81.5) |
| T-008 | Data | Vendor processes authentication or session data | FFIEC Information Security |
| T-009 | Operational | Cloud or SaaS integrates with core / IdP / email / payments | FFIEC AIO; Interagency TPRM 2023 |
| T-010 | Operational | Item is BIA-critical (Tier 1/2) | FFIEC Business Continuity Management |
| T-011 | Operational | Vendor delivers / installs / updates software on organization systems | FFIEC Outsourcing; Interagency TPRM 2023 |
| T-019 | Cloud | IdP enterprise application with delegated or app permissions | FFIEC Information Security; CCPA/CPRA |
| T-020 | Hardware | Firmware or embedded software on organization-owned hardware | FFIEC AIO; CISA secure-by-design |

Optional **abbreviated TPRM** (expedited path) is permitted only for catalog families pre-approved by the TPRM officer (for example a standard productivity suite). Abbreviated does not mean omitted; the determination task is still recorded.

---

## Inventory trigger conditions

Any one of these triggers the inventory gate.

| Trigger ID | Condition | Notes |
|---|---|---|
| T-012 | Installs executable / service / scheduled task on a managed device | TPRM only if a separate trigger applies |
| T-013 | Browser extension / plugin / add-on (any user count) | Inventory record by extension ID + version always; TPRM when publisher is a vendor or extension touches NPI/PI |
| T-014 | Driver or kernel-mode component | Inventory always; TPRM when from a paid vendor; executive security approval mandatory under typical policy |
| T-015 | Mobile application managed by MDM | Inventory always; TPRM if vendor or paid distribution |
| T-016 | Persistent agent (RMM / backup / monitoring) | Inventory and TPRM always |
| T-017 | PowerShell / Python / shell scripts deployed at scale | Inventory yes; TPRM only if sourced under contract |
| T-018 | Container image used in workloads | Inventory yes; TPRM if image is from a vendor / paid registry |
| T-019 | IdP enterprise application with delegated or app permissions | Link-only inventory record acceptable; TPRM yes |
| T-021 | Open-source without commercial vendor | Inventory yes; TPRM only if support contract or hosting added |
| T-022 | Free SaaS with no contract and no NPI/PI | Link-only inventory when integrated; TPRM only if Legal flags binding terms |

A pure SaaS without an endpoint component may use a **link-only** inventory record that points to the application portfolio entry. Coordinate with enterprise architecture if you have that function.

---

## What the gates produce

Each gate produces one record. The records are the evidence package an examiner or auditor expects.

### TPRM determination (always)

- Cited matrix row that triggered the gate.
- Risk tier assigned.
- Vendor due diligence file or link.
- Contract / DPA reference (or note that none applies).
- Verdict: in scope / out of scope. If in scope, then approve / approve with conditions / deny.

A reference template: [`templates/tprm-determination.md`](templates/tprm-determination.md).

### Inventory determination (always) and configuration registration (when in scope)

- Cited matrix row that triggered the gate.
- Inventory record fields populated per [`templates/inventory-record-fields.md`](templates/inventory-record-fields.md).
- Verdict: in scope / out of scope. If in scope, then a link or ID in the system of record.

The fields template includes:

```
Record ID:
Vendor legal name:
Product name:
Version:
SHA-256 of installer (or "N/A - link-only SaaS"):
Platform:
Business owner:
IS reviewer:
Decision date:
Next reassessment date:
Criticality (BIA tier):
Data class touched:
EOL / EOS date:
Deployment method:
Allowlist scope (extension ID + version, certificate thumbprint, hash, etc.):
Decommission task placeholder:
```

---

## When commercial terms enter mid-stream

Watch for the common pattern: a request starts as "free trial" and becomes "paid subscription" two weeks later when Procurement processes the order. Two practical defenses:

1. The intake form's "Click-through terms accepted" boolean and "Contract attached" attachment trigger Legal review automatically. Closing a request as "no contract" without those checkboxes is grounds for re-opening.
2. A monthly TPRM-driven sweep of new SaaS contracts versus the inventory program and your intake system request log. Contracts signed without an in-scope ticket are reopened.

---

## Practical recommendation: parallel, not serial

Run TPRM and inventory determinations as **parallel** lanes alongside IS and the threat and detection review lane. If you serialize (IS -> security operations -> TPRM -> inventory), even a clean T1 request takes a month. If you parallelize, a clean T1 closes in a week.

The state machine for "Approved to Deploy" still requires all required lanes Closed Complete; parallel means starting them at the same time, not skipping any.

---

## What this is not

These gates are not a substitute for:

- A vendor risk program with ongoing monitoring (breach feeds, financial health, sanctions, fourth-party changes).
- A contract repository with renewal tracking.
- Legal review of every new SaaS that touches NPI/PI.
- An IAM review of OAuth scopes and admin consent grants.

The gates **route** the request to those programs. The programs themselves still need to exist.

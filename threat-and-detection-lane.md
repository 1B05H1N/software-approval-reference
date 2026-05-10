# Threat and detection review lane

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why a single lane

Many organizations do not have separate teams for threat intelligence, threat operations, and detection engineering. They have one security operations function - sometimes one person - covering all of it. Forcing three separate review tickets per request creates ceremony without value.

Treat the work as one **lane** with three sub-checklists. A single reviewer may complete all three. A larger team may split work by specialty on the same ticket. Either way, the output is one verdict.

---

## What each sub-area answers

| Sub-area | Question answered | Primary outputs |
|---|---|---|
| Threat intelligence | Who is this vendor / certificate / infrastructure in TI feeds? Sanctions or geopolitical context? Known abuse? | TI summary, verdict, citations |
| Operations alignment | Is this consistent with the organization's threat profile and control baseline for this business line? Any intel-driven hunt hypotheses? | Risk context, monitoring recommendations |
| Detection coverage | Do we detect the behaviors observed in the sandbox? Are EDR/SIEM detections sufficient? Runbook update needed? | Detection coverage statement, backlog items |

---

## Inputs from the IS technical review

The IS analyst attaches the following before the lane work starts. Missing inputs means return without starting the time-box.

- Vendor legal name, product name, version, Catalog ID.
- SHA-256 of installer.
- Code-signing transcript (subject, issuer, serial, thumbprint, validity, EV/OV).
- Sandbox run IDs (standard-user; admin if applicable).
- Process tree summary.
- Persistence summary (registry run keys, services, scheduled tasks, drivers loaded).
- Filesystem and registry change summary.
- Network IOC list: domains, IPs, URL paths, JA3 if available, DNS, TLS SNI.
- Static-triage notes (tier-dependent).
- KEV/NVD search notes.
- IS preliminary verdict and proposed risk rating.

---

## Time-box

| Path | SLA |
|---|---|
| Standard | 3 business days from receipt of complete input |
| Emergency change | 1 business day pre-deploy + post-deploy review within 5 business days |
| Reassessment (annual or version change) | 5 business days |

---

## Threat intelligence sub-procedure

1. Query the internal TI platform (or maintained TI knowledge base) for:
   - Vendor legal name and parent organization.
   - Code-signing subject CN and certificate thumbprint.
   - All distinct domains and IPs from the IOC list.
   - Hashes of dropped files reported by the sandbox.
2. Query approved external references - only those Legal and Procurement have cleared for institutional use:
   - [CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) for the product and bundled libraries.
   - [NIST NVD](https://nvd.nist.gov/) for the product and version.
   - WHOIS / passive DNS via approved tooling - do not submit confidential filenames or proprietary URLs to public services.
   - Drivers: [Microsoft Vulnerable Driver Blocklist](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules) and [LOLDrivers](https://www.loldrivers.io/).
3. Apply sanctions and geopolitical screening per organizational TPRM and Legal guidance:
   - [OFAC sanctions lists](https://ofac.treasury.gov/sanctions-list-service) for the vendor entity and beneficial owners. TPRM owns the primary screen; the lane records confirmation.
   - Country-of-origin and country-of-development considerations for sensitive software classes (security agents, cryptography).
4. Record threat intelligence findings in the SecOps Review Record with citations (source, query date, query string).
5. Data-handling rule: only hashes, IOCs, and vendor-public information may be submitted to external services. Do not upload installers, sandbox PDFs, customer data, or internal documents to free or public-tier APIs.

---

## Operations alignment sub-procedure

1. Map the request to:
   - The applicable Catalog ID and tier - see [Catalog](catalog-template.md).
   - Institutional threat priorities (e.g., ransomware, credential theft, supply chain compromise, insider misuse).
   - Business-line risk profile (retail, commercial, treasury, etc.).
2. Evaluate alignment with:
   - Existing control baselines (EDR, allowlisting, network segmentation).
   - Acceptable behaviors observed in the sandbox vs anomalous behaviors that exceed baseline tolerance.
   - Hunt hypotheses worth opening (record as backlog entries).
3. Output a written **risk context statement** with one of:
   - Acceptable as-is.
   - Acceptable with monitoring (specify monitoring).
   - Escalate to deeper IS analysis (state what additional analysis).
   - Recommend deny.

---

## Detection coverage sub-procedure

1. For each behavior observed in the sandbox report, confirm visibility in the EDR and SIEM:

| Behavior class | Required visibility check |
|---|---|
| Process ancestry | EDR retention covers the spawning path |
| File writes to sensitive paths | EDR file-event coverage and detection rule presence |
| Registry persistence (Run, services, scheduled tasks) | EDR registry/persistence telemetry and existing rules |
| Driver / kernel module load | EDR driver telemetry; cross-check with the vulnerable driver blocklist |
| Outbound network connections | Proxy / firewall logging covers destinations; SIEM correlation rule exists |
| LSASS access, AMSI/ETW tampering, process injection APIs | Existing high-fidelity detections; if absent, raise gap |

2. If a behavior is not detected today, open a backlog item for detection content development. Link the work item ID on the ticket.
3. If the behavior is **expected** for the software (e.g., a backup agent legitimately enumerates files), document the suppression rationale and the post-deploy monitoring plan to detect deviation.
4. For software the operations team will need to run (security agents, monitoring tools), confirm the runbook for alerts and ownership.
5. Output a written **detection coverage statement** with one of:
   - Adequate coverage.
   - Adequate coverage with new detection content required (linked).
   - Coverage gap - deny until content delivered.

---

## Unified verdict

The lane lead consolidates threat intelligence, operations alignment, and detection coverage findings into one of:

| Verdict | Meaning | Allowed actions |
|---|---|---|
| Approve | All three sub-areas clear; no conditions | Lane closes Approved |
| Approve with conditions | Specific monitoring, suppression, or scope limits | Conditions enforced as deployment constraints; recorded as compensating controls |
| Hold for more IS analysis | Insufficient sandbox depth or contradictory IOCs | Returned to IS with specific asks |
| Deny | Material risk that conditions cannot mitigate | Lane closes Denied; exception path required to override |

The verdict is recorded as a single approval action on the SecOps task with named role sign-off.

---

## Record template

Use [`templates/secops-review-record.md`](templates/secops-review-record.md). Inline copy below for reference:

```
SecOps Review Record

Request ID:                          Date:
Catalog ID:                          Risk tier (proposed):
Product:                             Version:
Vendor:                              Code-signing CN:

Threat intelligence
  TI platform queries: [list]
  External references (with date): [list]
  Sanctions / geopolitical: [findings]
  Verdict: clear / concern / blocker
  Citations: [source, query date]

Operations alignment
  Threat priority alignment: [statement]
  Business-line context: [statement]
  Hunt hypotheses opened: [IDs]
  Verdict: acceptable / acceptable-with-monitoring / escalate / deny

Detection coverage
  Detection coverage by behavior class: [table]
  New content stories: [IDs]
  Suppression / monitoring plan (if applicable): [text]
  Runbook updates: [link]
  Verdict: adequate / adequate-with-content / gap

Unified verdict: Approve / Approve with conditions / Hold / Deny
Conditions (if any):
SecOps reviewer:                     Date:
SecOps approver (lead):              Date:
```

---

## What this lane does that pure sandbox detonation does not

If today the only routine activity is sandbox detonation, this lane adds:

- A mandatory TI query step on every request.
- A written threat-priority alignment statement on every request.
- A written detection coverage statement and backlog link on every request.
- A single unified verdict recorded on the ticket.
- A backlog of detection gaps closed because of this lane - measurable evidence of program value.

These are operational changes; no purchased tooling is required to start.

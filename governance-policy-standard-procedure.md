# Governance: Policy, Standard, Procedure

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## The hierarchy

Most organizations work in three layers - short, sharp, and not interchangeable.

| Layer | Audience | Length | Approver | Cadence |
|---|---|---|---|---|
| **Policy** | Board, executive leadership | 2 - 5 pages | Board Risk Committee or delegated authority | Annual |
| **Standard** | Operational leaders, control owners | 5 - 15 pages | CISO | Annual |
| **Procedure** | Practitioners | As long as needed | IS / IT / TPRM lead | As changes warrant |
| **Guideline** | Anyone | Optional | Any owner | Optional |

A request system enforces the Procedure; the Procedure implements the Standard; the Standard implements the Policy; the Policy is what regulators and the board read first.

---

## Policy template

```
Document ID: ISP-SW-001
Version: 1.0 (Draft)
Owner: Chief Information Security Officer
Approver: Board Risk Committee
Effective Date: TBD
Review Cycle: Annual

1. Purpose

This policy establishes mandatory requirements for the intake, review,
approval, deployment, ongoing oversight, and decommissioning of software
used on or by [Organization] systems. It supports [Organization]'s
obligations under FFIEC IT Examination Handbook expectations, the
Interagency Guidance on Third-Party Relationships (2023), the GLBA
Safeguards Rule (16 CFR Part 314), California Civil Code 1798.81.5,
the CCPA/CPRA where applicable, and other regulatory regimes that bind
[Organization].

2. Scope

This policy applies to all employees, contractors, and third parties
who request, approve, deploy, or use software on [Organization]-managed
endpoints, servers, virtual desktops, mobile devices, or cloud workloads.
In-scope items include commercial and open-source applications, browser
extensions, plugins, drivers, kernel-mode components, persistent agents,
mobile applications, scripts deployed at scale, container images,
firmware, and SaaS clients registered against the identity provider as
enterprise applications.

3. Policy statements

3.1 No in-scope software shall be installed, executed, or persistently
used on [Organization] systems without documented approval recorded in
the authoritative request system.

3.2 Approval requires concurrent dispositions from Information Security,
Third-Party Risk Management (where the trigger conditions in the
Standard apply), and Information Technology with approved software
inventory registration (where the trigger conditions in the Standard
apply). The Information Security disposition incorporates the unified
threat and detection review verdict.

3.3 [Organization] shall maintain a default-deny posture for software
execution on managed endpoints through application allowlisting, and a
default-deny browser extension posture with explicit allowlisting by
extension identifier and pinned version.

3.4 Drivers and kernel-mode components require enhanced review and
CISO approval before deployment.

3.5 All approved software shall be reassessed at least annually.
Drivers and browser extensions shall be reassessed on every version
change. Triggered reassessment occurs on vendor breach disclosure,
ownership change, KEV-listed CVE in a bundled component, or anomalous
behavior in production.

3.6 Software acquired through a paid subscription, license, order
form, master agreement, terms of service binding [Organization], data
protection agreement, or any third-party relationship that creates
risk to customers or to [Organization] shall obtain TPRM approval
prior to deployment.

3.7 Browser extensions, drivers, and third-party-furnished software
are explicitly in scope for inventory registration and, where the Standard
triggers apply, for TPRM.

3.8 Exceptions require written CISO approval, are time-bound, are
documented in the exception register, and require documented
compensating controls.

3.9 Violations may result in removal of unauthorized software,
allowlisting blocks, and disciplinary action consistent with the
[Organization] code of conduct.

4. Roles

Board Risk Committee approves the policy and reviews program metrics.
CISO owns the policy, approves high-risk and exception requests.
Information Security executes technical review and consolidates the IS
verdict, including the unified threat and detection review.
TPRM executes vendor due diligence and ongoing monitoring.
IT and inventory administration owns compatibility, packaging, inventory registration, and deployment.
Business owners provide justification and annual attestation.
All personnel comply.

5. Enforcement

Compliance is monitored through endpoint allowlisting telemetry,
monthly inventory reconciliation across endpoint and identity tools,
and periodic audit. Findings are reported to the CISO and to the Board
Risk Committee per the Standard.

6. Definitions and references

See [Standard].

7. Revision history
```

---

## Standard template

```
Document ID: ISS-SW-001
Version: 1.0 (Draft)
Owner: CISO
Approver: CISO
Parent Policy: ISP-SW-001

1. Purpose

Defines the mandatory technical and procedural requirements implementing
the parent Policy.

2. Approval gates

2.1 In-scope software requires concurrent approvals from:
- Information Security (inclusive of the unified threat and detection review verdict)
- Third-Party Risk Management when any trigger in section 4 applies
- IT with inventory registration when any trigger in section 5 applies

2.2 Elevated-risk approvals:
- Low/Medium: IS Manager
- High: CISO
- Critical, kernel driver, or browser extension with broad permissions:
  CISO with Risk Committee notification

2.3 No item moves to "Approved to Deploy" until all required tasks are
closed with attached evidence and digital sign-off by the named
approver role.

3. IS review requirements (minimum)

Provenance: source verification, SHA-256 capture, code signing
validation.
Reputation: internal denylist, CISA KEV, NIST NVD; for drivers, the
Microsoft Vulnerable Driver Blocklist and LOLDrivers cross-check.
Static triage (tier-dependent): imports, sections, entropy, embedded
resources.
Dynamic analysis: detonation in the approved sandbox in standard-user
context, plus admin/privileged context where the installer requires
elevation.
Unified threat and detection review verdict: required on every IS review.
Standardized record: completed and stored on the request, retained per
records schedule.

4. TPRM trigger conditions (any one triggers the gate)

- Paid subscription, license, order form, master agreement, statement
  of work, or reseller arrangement.
- Click-through EULA or terms of service binding [Organization].
- Data Processing Agreement, BAA-equivalent obligation, or named
  subprocessors.
- Vendor accesses, stores, processes, or transmits NPI/PI as defined by
  Legal under applicable law.
- Cloud or SaaS that integrates with core systems, IdP, email,
  customer-facing channels, or payment rails.
- Item meets institutional criticality thresholds in the Business
  Impact Analysis.
- Outsourcing or material third-party service per Interagency Guidance.
- Vendor delivers, installs, updates, or remotely manages software on
  [Organization] systems (third-party furnished).

5. Inventory trigger conditions (any one triggers the gate)

- Item installs an executable, extension, mobile app, driver, agent,
  service, or scheduled task on a managed device.
- Item is delivered through a third-party-furnished channel.
- Item appears during inventory reconciliation and is not a documented
  OS component.
- Item is a SaaS enterprise application registered in the IdP with
  delegated or application permissions.

6. Endpoint controls

6.1 Application allowlisting enforced on Windows via WDAC or AppLocker
and on macOS via Gatekeeper plus MDM allowlist.
6.2 Browser extension policy: default-deny with allowlist by extension
ID and pinned version.
6.3 HVCI / Memory Integrity enabled fleet-wide on supported Windows
endpoints.
6.4 Microsoft Vulnerable Driver Blocklist enforced on Windows.

7. Reassessment

Annual cadence; on every version change for drivers and browser
extensions; on KEV-listed CVE in a bundled component; on vendor breach
disclosure or ownership change; on anomalous production behavior.

8. Decommissioning

Removal from allowlist, uninstall packaged and deployed, inventory record
retired, data destruction attestation when the vendor held
[Organization] data.

9. SLAs

IS technical review: 5 business days
threat and detection review verdict: 3 business days
TPRM, existing vendor: 10 business days
TPRM, new vendor: 15 business days
IT review and inventory record creation: 3 business days
Decision consolidation: 2 business days
Emergency change: 1 business day pre-deploy + 5 business days
post-deploy review

10. Tiering

T1: major vendor, signed, prior approval family, minor/patch version
T2: new vendor or new major version
T3: extension, driver, agent, kernel, broad data access
T4: critical, unsigned, or anomalous

11. Risk rating matrix

Privilege:        standard / admin install / persistent admin / kernel
Data class:       public / internal / confidential / restricted (NPI/PCI)
Network egress:   none / vendor-only / multiple known / uncategorized
Vendor maturity:  Tier 1 / Tier 2 / Tier 3 / unknown
Code signing:     EV / OV / self-signed / unsigned
Sandbox:          clean / minor / concerning / malicious-like
User base:        team / department / enterprise / privileged users

Highest individual factor sets the floor for the overall rating.

12. Metrics, exceptions, and net-new tooling

Metrics tracked monthly, reported quarterly to CISO and Risk Committee.
Exceptions documented in the exception register, time-bound (max 12
months), CISO-approved, reviewed quarterly.
Net-new paid capability requires a written business case prior to
procurement (see purchase justification template).

13. Revision history
```

---

## Procedure template

The Standard is enforceable only if a Procedure operationalizes it. The Procedure is the lived document - the Standard rarely changes; the Procedure changes whenever your tooling changes.

```
Document ID: ISPR-SW-001
Version: 1.0 (Draft)
Owner: Information Security
Parent Standard: ISS-SW-001

1. Intake (Requester)

The requester submits a request in the authoritative system with all
required fields populated. Incomplete requests are auto-rejected and
returned to the requester. See "Intake and risk tiering" reference.

2. Pre-checks (Automated)

Hash lookup against internal denylist and prior-review knowledge base.
KEV/NVD search on product and version. Driver block list and LOLDrivers
cross-check. Browser extension store status check. SaaS appId existence
check. Auto-reject conditions: hash on internal denylist; driver on
vulnerable driver blocklist; extension delisted from store.

3. Parallel reviews (routed concurrently)

3.1 IS technical review (AppSec analyst). See "IS technical review
runbook".
3.2 threat and detection review verdict. See "Threat and detection lane".
3.3 TPRM determination and review (if in scope). See "TPRM and inventory gates".
3.4 IT review and inventory determination. See "TPRM and inventory gates".

4. Decision consolidation

When all required tasks are Closed Complete with attachments, the IS
Manager (or named consolidating role) applies the risk rating matrix
and routes per section 2.2 of the Standard.

5. Inventory registration

IT creates or updates the configuration item or inventory record with vendor, product, version, hash,
business owner, IS reviewer, decision date, next review date,
criticality, data class, EOL date.

6. Deployment

IT packages via the organization's endpoint management or deployment tooling. IT adds to the allowlist (WDAC / AppLocker / browser
policy / driver allowlist). Phased rollout: pilot ring then broad.
Security operations monitors deployment for anomalies.

7. Continuous monitoring

SBOM stored where feasible; CVE monitoring continuous. Vendor breach
feed monitored by TPRM. EDR telemetry baselined by SOC. Annual
reassessment task auto-created.

8. Reassessment

Triggered annually or on event (version change for drivers/extensions,
new KEV CVE, vendor breach, ownership change). Same procedure as
initial review with delta focus.

9. Decommissioning

Business owner submits decommission request. IT removes from
allowlist and pushes uninstall. IT retires inventory record. TPRM coordinates
data destruction attestation if applicable. IS confirms removal in
EDR telemetry.

10. Exceptions

Exception requests routed to CISO. Maximum duration 12 months.
Compensating controls documented. Tracked in the exception register.
Reviewed quarterly.

11. Records and retention

All records retained per organization records schedule (typically a
minimum of seven years for regulatory evidence).

12. Revision history
```

---

## What you actually need to have on hand

If the regulator, auditor, or board asks tomorrow:

- The signed Policy with the date the Risk Committee ratified it.
- The signed Standard.
- The Procedure.
- The current catalog (the index of which lanes apply per software class).
- Ten sample IS Review Records spanning all four tiers.
- Five sample threat and detection review verdicts.
- Five sample TPRM determinations citing the trigger matrix.
- The last three monthly inventory reconciliation attestations.
- The last quarterly Risk Committee package.
- The exception register snapshot.

If any of those does not exist, the program is not yet defensible. The [metrics and risk register](metrics-and-risk-register.md) reference includes the residual-risk acceptance language to use until the program is ready.

# Metrics and Risk Register

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## What gets measured

Metrics tracked monthly in the request system or the GRC platform. Reported quarterly to the CISO and Risk Committee.

### Workflow KPIs

| KPI | Definition | Target |
|---|---|---|
| SLA adherence (IS) | % requests with IS task closed within 5 business days | >= 90% |
| SLA adherence (threat and detection review) | % requests with the unified verdict closed within 3 business days | >= 90% |
| SLA adherence (TPRM, existing vendor) | % within 10 business days | >= 90% |
| First-pass evidence completeness | % requests passing pre-checks without rework | >= 90% |
| Decision consolidation lead time | Median calendar days from submit to decision | <= 12 days for T1/T2; <= 30 days for T3/T4 |
| Backlog | Open requests > 30 days, by lane | < 5% of open volume |

### Inventory KPIs

| KPI | Definition | Target |
|---|---|---|
| Inventory integrity rate | Green rows / total rows in monthly reconciliation | >= 95% |
| Yellow item aging | Open Yellow > 30 / 60 / 90 days | trending down month over month |
| Red item time-to-contain | Median hours from Red detection to containment action | <= 48 hours |
| Coverage | % managed assets reporting into at least one endpoint source | >= 99% |
| Inventory coverage | % distinct (publisher, product, version) with inventory record | >= 95% |

### Risk KPIs

| KPI | Definition | Target |
|---|---|---|
| Exception count | Open exceptions in register | trending down |
| Exceptions overdue | Exceptions past sunset date | 0 |
| Reassessments on schedule | Annual + version-bump reassessments completed on time | >= 95% |
| Detection gaps | New gaps opened by SOC lane vs gaps closed | net negative quarter over quarter |
| Allowlisting drift | Installed binaries not in allowlist (post-enforce) | 0 outside exception |

---

## Examiner-facing evidence to assemble on demand

- Approved Policy and Standard with version history.
- Sample of 10 IS Review Records across tiers.
- Sample of 5 threat and detection review verdicts.
- Sample of 5 TPRM determinations citing the matrix.
- Last three monthly inventory attestations.
- Last quarterly Risk Committee package.
- Exception register snapshot.

The samples should be rolled monthly so that "give me the last 10" always returns the most recent decisions, not curated showcase records.

---

## Risk register (starter entries)

Each entry: ID, description, regulatory basis, current rating, mitigation, owner, target date, residual risk acceptance.

### RR-SW-001 - Single dynamic analysis engine

- Description: Only one commercial sandbox in use; sandbox-aware evasion can blind analysis.
- Basis: FFIEC Information Security; defense-in-depth principles.
- Current rating: Medium.
- Mitigation: Enforce dual-run (standard + admin) and reverse engineering triggers; revisit second-opinion sandbox business case when metrics justify.
- Owner: IS Manager.
- Target date: Quarterly evaluation.
- Acceptance: CISO sign-off on residual risk pending business case decision.

### RR-SW-002 - Browser extensions historically outside TPRM and inventory

- Description: Until effective date, extensions bypassed gates.
- Basis: FFIEC AIO; CCPA/CPRA where extensions touch customer data.
- Current rating: High at start; trending to Low after enforce phase.
- Mitigation: Discovery in Phase 0, inclusion in catalog in Phase 1, deny-default + per-ID/per-version allowlist in Phase 2.
- Owner: IS Manager + Endpoint engineering.
- Target date: Phase 2 enforcement complete.
- Acceptance: CISO + business risk owner during Phase 0 - 1.

### RR-SW-003 - Incomplete inventory across endpoint and identity tools

- Description: Reconciliation between CrowdStrike, MDE, KACE, Lookout, Intune, and Entra has not been governed.
- Basis: FFIEC AIO; California Civil Code 1798.81.5.
- Current rating: High.
- Mitigation: Monthly reconciliation playbook with named owners and KPI 95% inventory integrity rate.
- Owner: IT inventory steward.
- Target date: 95% by Day 180.
- Acceptance: CISO acknowledges interim risk with monthly reporting.

### RR-SW-004 - Third-party-furnished software provenance

- Description: Vendor-delivered installers and remote-pushed updates lack consistent provenance and change notification.
- Basis: FFIEC Outsourcing; Interagency TPRM 2023.
- Current rating: High.
- Mitigation: Catalog SW-CAT-050 enforces evidence requirements and TPRM gate; contracts amended through TPRM at next renewal cycle.
- Owner: TPRM officer.
- Target date: Catalog enforcement at Phase 1; contract amendments rolling.
- Acceptance: CISO during interim.

### RR-SW-005 - No SBOM / CVE visibility for installed software

- Description: Bundled libraries are not visible; Log4Shell-class events would be slow to triage.
- Basis: NIST SSDF SP 800-218; FFIEC AIO; OWASP SCVS.
- Current rating: Medium.
- Mitigation: Syft + Grype/Trivy/OSV-Scanner where formats permit; document gaps; reassess paid SCA at later phase.
- Owner: IS Manager.
- Target date: Quarterly evaluation.
- Acceptance: CISO during interim.

### RR-SW-006 - No application allowlisting

- Description: Any signed binary can execute on managed endpoints today.
- Basis: FFIEC Information Security; CIS Control 2 and 7.
- Current rating: High.
- Mitigation: WDAC / AppLocker audit then enforce per Phase 2; HVCI; Microsoft Vulnerable Driver Blocklist.
- Owner: Endpoint engineering + IS.
- Target date: Pilot enforce by Day 150; broad fleet by Day 240.
- Acceptance: CISO during Phase 0 - 1.

### RR-SW-007 - Free public services and data handling

- Description: Free-tier malware analysis and reputation services have terms of service that may not be appropriate for institutional use.
- Basis: GLBA Safeguards; CCPA/CPRA; vendor-of-record obligations.
- Current rating: Medium.
- Mitigation: IS procedure restricts use of free services until Legal and Procurement approve; only hashes / IOCs may be submitted; no installers, no internal documents.
- Owner: IS Manager + Legal.
- Target date: Standing control.
- Acceptance: N/A; control in place.

### RR-SW-008 - Single deployment authority not yet defined

- Description: Without a single named owner of "ready to deploy" the workflow can stall or duplicate authority.
- Basis: FFIEC Management booklet.
- Current rating: Medium.
- Mitigation: Standard names the IS Manager for Decision Consolidation; request-system state machine enforces.
- Owner: IS Manager.
- Target date: Phase 1 go-live.
- Acceptance: N/A once enforced.

### RR-SW-009 - AI/LLM-integrated software entering the environment without targeted review

- Description: Most modern SaaS embeds an LLM somewhere in the workflow; data flows to model providers may not be disclosed in the marketing copy.
- Basis: NIST AI RMF 100-1; OWASP Top 10 for LLM Applications; CCPA/CPRA.
- Current rating: Medium - High depending on customer-data exposure.
- Mitigation: Mandatory "AI/LLM-integrated" intake field; AI/LLM addendum to IS technical review; SW-CAT-130 / SW-CAT-140 in catalog.
- Owner: IS Manager.
- Target date: Phase 1 go-live; ongoing.
- Acceptance: CISO + business risk owner for legacy AI-integrated tools pending re-review.

---

## Phased rollout (suggested)

The metrics and risk register exist to support a phased rollout. The phases mirror what most organizations actually do.

### Phase 0 - Stop the bleeding (Days 0 - 30)

- CISO memo: no new non-standard installs without a request ticket; exceptions CISO-only with 30-day expiry.
- Browser enterprise policy in report-only mode (capture extensions in use today).
- Initial inventory exports from each source; first reconciliation.
- Top-10 containment of highest-prevalence unknown items.
- Begin using the IS Review Record template even while workflow is imperfect.
- Risk acceptance package signed by CISO and CIO covering the residual gap.

### Phase 1 - Workflow and catalog (Days 30 - 90)

- Ratify Policy at Risk Committee. Issue Standard. Build the request-system catalog item.
- Stand up the unified threat and detection review lane.
- Operationalize TPRM determination and inventory determination as required tasks.
- Seed the catalog. Begin monthly reconciliation. Stand up the exception register.

### Phase 2 - Technical depth and endpoint controls (Days 90 - 180)

- Enable WDAC or AppLocker on Windows in audit mode; tune; enforce in pilot ring; phase to broad fleet.
- Browser enterprise policy: report-only -> default-deny + per-ID/per-version allowlist.
- HVCI / Memory Integrity enabled; Microsoft Vulnerable Driver Blocklist enforced.
- Reassessment cadence active. Baseline sweep waves 1 - 3.

### Phase 3 - Optimization (Day 180+)

- Quarterly metrics to Risk Committee.
- Vendor breach monitoring feed into auto-reassessment trigger.
- SBOM expansion using Syft + Grype/Trivy/OSV-Scanner where artifact format permits.
- Evaluate paid second-opinion sandbox, commercial SBOM platform, or commercial extension management - only with the [purchase justification template](purchase-justification-template.md).

### Sign-off required at each phase transition

| Transition | Required sign-off |
|---|---|
| Phase 0 -> Phase 1 | CISO acknowledges baseline; Risk Committee receives Phase 1 plan |
| Phase 1 -> Phase 2 | CISO confirms workflow live and two attestations completed |
| Phase 2 -> Phase 3 | CISO confirms enforce-mode active and baseline waves complete |
| Any net-new purchase | Business case approved per Standard |

---

## What good looks like in 12 months

- A signed, ratified Policy and Standard with version history.
- An operational request workflow with mandatory parallel lanes.
- A monthly inventory reconciliation with attestation, retained for examiner inspection.
- An exception register with declining open count and zero overdue.
- Quarterly metrics packs delivered to the Risk Committee with the same KPIs each quarter.
- Net-new purchases (if any) made with business cases on file.
- A risk register where Phase 0 entries have either been mitigated or are documented as accepted with named owners and sunset dates.

The shorthand: an examiner can audit the program in a single afternoon because every decision has a record and every record has a citation.

# Third-Party Furnished Software

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## What this means

"Third-party furnished" software is software that an external party - under contract or under an integration arrangement - delivers to or installs on your environment. It includes:

- Vendor installers dropped on your endpoints during onboarding (e.g., a managed service provider's RMM agent).
- Vendor-pushed updates over a vendor-managed channel.
- Vendor-managed appliances (the firmware and OS on the box are vendor software running in your environment).
- Vendor-bundled libraries inside applications you license.
- White-labeled software you resell or operate.

These items historically slip past the workflow because the requester is internal and the request is often "the vendor said to install this." That answer is not a substitute for IS, TPRM, and inventory review.

---

## Default posture

- Treat as in-scope at T2 minimum. Persistent agents and kernel components escalate to T3 / T4 per the standard tiering.
- TPRM gate is mandatory because there is always a contract or service agreement.
- inventory record is mandatory.
- Contract must include change notification language (see below).
- Vendor must supply the SHA-256 and the signing identity for every artifact they deliver.

---

## Contract clauses to require

Work with Legal and TPRM. The following clause themes are common and defensible:

1. **Software identity disclosure.** Vendor will provide, in writing, the identity of every binary, driver, browser extension, agent, container image, or firmware artifact they install on or push to organizational systems. Identity includes vendor, product, version, SHA-256, and signing identity.
2. **Change notification.** Vendor will provide advance notice of changes to delivered software, including version updates, dependency changes, and signing identity changes. Notice period: typically 30 days for non-emergency changes, 24 hours for emergency security updates.
3. **Subprocessor disclosure.** Vendor will identify and provide notice of changes to subprocessors and fourth-party software components delivered as part of the service.
4. **Vulnerability handling.** Vendor will disclose vulnerabilities in delivered software per a defined SLA tied to severity. KEV-listed vulnerabilities trigger immediate disclosure.
5. **Audit rights.** Right to receive SOC 2 Type II reports, recent penetration test summaries, and SBOMs for delivered components on request.
6. **Termination and removal.** On termination, vendor will assist in removal of all delivered components and provide attestation of any organizational data destruction.

The [Interagency Guidance on Third-Party Relationships (June 2023)](https://www.federalreserve.gov/newsevents/pressreleases/files/bcreg20230606a1.pdf) is the underlying framework regulators will use; read sections IV (Due Diligence) and VI (Ongoing Monitoring) before drafting clauses.

---

## Step-by-step intake of vendor-delivered software

### Step 1 - Document the delivery channel

- Who pushes the software (vendor RMM, vendor engineer with VPN access, vendor-managed update server).
- How the artifact reaches the endpoint (signed download, manual transfer, package repository).
- When updates happen (event-driven, scheduled, on-demand).

If the answer to "how" is "vendor RDPs in and runs the installer," that is itself a finding. Route through TPRM and IS for an alternative.

### Step 2 - Capture identity

For every artifact:

- Vendor legal name.
- Product and version.
- SHA-256 of the artifact (analyst-computed, not vendor-asserted).
- Signing identity.
- Source URL or other origin reference.

Vendor-asserted hashes are useful as a check; they are not a substitute for analyst capture.

### Step 3 - Run the standard IS technical review

The [IS technical review runbook](is-technical-review-runbook.md) applies. There is no separate, lighter procedure for vendor-furnished software - the risk is the same regardless of who hit "install."

### Step 4 - Run the threat and detection review lane

Same as any other request. Pay extra attention to:

- Vendor's other products in your environment (concentration risk).
- Vendor's incident history (recent breaches involving the vendor or their subprocessors).
- The behavior of the delivered software vs the vendor's claimed behavior (a vendor agent that beacons to addresses outside the documented vendor backend is a finding).

### Step 5 - TPRM determination and contract review

TPRM confirms the trigger conditions, validates contract clauses, and records subprocessors. Legal reviews the change-notification and disclosure clauses if they are absent. Push contract amendments at the next renewal where current contracts lack the clauses.

### Step 6 - inventory record

Create a CI per (vendor, product, version, SHA-256). The CI's owner is the internal business owner (not the vendor). The CI's reassessment trigger is "every vendor-delivered version change."

### Step 7 - Deployment and monitoring

- Allowlist by signing thumbprint and version where feasible.
- Subscribe to vendor security advisories.
- SOC monitors vendor-driven deployments for anomalies (e.g., a vendor agent that suddenly beacons to a new host).

---

## Common patterns and how to handle them

| Pattern | Handling |
|---|---|
| Vendor RMM agent on every managed endpoint | T3, full technical security and threat-and-detection review, TPRM, inventory program. Pin version. Subscribe to advisories. |
| Vendor-managed appliance (e.g., a security appliance) | Treat firmware and bundled OS as software. T3 / T4. CISO approval. inventory record for the appliance and a separate sub-record for material firmware updates. |
| Vendor pushes a kernel driver as part of an installer | T4. Driver review applies. CISO approval. |
| Vendor library bundled inside a licensed application | Captured as part of the parent application's SBOM where feasible. KEV/NVD monitored. |
| White-label SaaS with bundled JS your users load | Treat the bundled JS as a browser-embedded component. CSP review. Subprocessor disclosure required. |
| MSP-installed scripts running with elevated privilege | T2 / T3. inventory record for each script package. Source review. Signing where supported. |

---

## Risk acceptance pattern when contract clauses are absent

You will inherit existing vendor relationships without modern contract clauses. The pragmatic interim:

1. Document the gap in the [exception register](templates/exception-register-entry.md).
2. Compensating controls: monitoring, hash pinning at deployment, manual change validation per release.
3. Sunset date: the next contract renewal.
4. CISO + business risk owner sign the acceptance.

This is exactly the pattern the [metrics and risk register](metrics-and-risk-register.md) is designed for.

# Purchase Justification Template

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## When to use this template

Any net-new paid capability proposed under the program - second-opinion sandbox, commercial SBOM/SCA platform, browser extension management product, RE subscription, threat intelligence feed, etc. - requires a written business case before procurement.

The point is not to block purchases. It is to make sure procurement decisions are made on evidence, with named owners, and with success metrics defined in advance.

---

## Template

```
Purchase Justification

Title:
Date:
Author:
Sponsor (named owner who will operate this):

1. Problem statement

State the specific gap relative to the Standard, Catalog, or Procedure
(e.g., "the Standard requires SBOM generation on T2+ items; Syft does
not yield to vendor X's installer format, leaving N% of T2+ items
without SBOM evidence").

2. Risk if unmitigated

Regulatory and operational consequences. Tie to authoritative
references (FFIEC, Interagency TPRM, GLBA, CCPA/CPRA, NIST). Avoid
hypotheticals; describe the concrete failure mode.

3. Free / open-source baseline

What we already do under existing license or OS controls and what
residual risk remains. Be honest - if Syft + Grype + Trivy +
OSV-Scanner cover 80% of the value, say so.

4. Proposed product

Vendor, license model, deployment model, integration points.

5. Total cost of ownership (3 years)

  License:                      $
  Implementation (one-time):    $
  FTE to operate (annual):      $
  Integration (one-time):       $
  Training (one-time):          $
  -----------------------------------
  Year 1 total:                 $
  Year 2 total:                 $
  Year 3 total:                 $
  3-year TCO:                   $

Use ranges when vendor pricing is not yet finalized; do not omit FTE.

6. Quantified value

Use ranges; do not over-claim:
  Hours saved per review type:
  SLA improvement (current vs target):
  Coverage delta (current % vs target %):
  Audit / examiner evidence time saved:
  Risk reduction qualitative narrative:

7. Success metrics (90 / 180 days)

KPIs that will be reported back to CISO and procurement to evaluate
whether the purchase delivered:
  Day 90 metrics:
  Day 180 metrics:

8. Dependencies

  IT:
  Authoritative request system administrator:
  Legal:
  TPRM:
  Procurement:
  Other:

9. Decision authority

  CISO for routine purchases.
  Risk Committee for material spend per organization threshold.

10. Decision

  [ ] Approve
  [ ] Defer to (date) with reason
  [ ] Reject with risk acceptance reference

Signature:                                Date:
```

---

## Worked example: second-opinion sandbox

```
Purchase Justification

Title: Second-opinion dynamic analysis (Joe Sandbox / ANY.RUN /
       commercial Hybrid Analysis)
Date: TBD
Author: IS Manager
Sponsor: IS Manager (operates), CISO (accountable)

1. Problem statement

The Standard requires dynamic analysis on every IS technical review.
Today the only available service is CrowdStrike Falcon Sandbox.
Sandbox-aware evasion (anti-VM, anti-debug, packer, geo-fenced
behavior, time-delayed payloads) results in inconclusive sandbox
reports on roughly N% of T3/T4 items per the last six months of
records, requiring escalation to manual reverse engineering for items
that a second engine would have resolved automatically.

2. Risk if unmitigated

Examiner exposure (FFIEC Information Security expectations on
defense-in-depth in malware analysis); analyst time consumed on
reverse engineering that does not always conclude; possibility of
approving an item whose true behavior the single engine missed.

3. Free / open-source baseline

CrowdStrike Falcon Sandbox covers the majority of submissions
adequately. Free public services (VirusTotal public, Hybrid Analysis
public) are not approved for institutional use due to ToS and data
handling. Self-hosting Cuckoo or CAPE is technically possible but
requires roughly N FTE-months to stand up and maintain a hardened
analysis environment, and does not provide the breadth of detonation
profiles a commercial second engine offers.

4. Proposed product

Joe Sandbox / ANY.RUN / commercial Hybrid Analysis evaluated on
parallel free trials. Selection based on:
  - Detonation profile breadth (Windows variants, macOS, mobile).
  - API integration with the request system.
  - Data handling clauses acceptable to Legal.
  - Pricing model (per-submission vs flat).

5. Total cost of ownership (3 years)

  License (estimate):               $20K - $60K / year
  Implementation:                   $5K one-time
  FTE to operate:                   0.1 FTE (existing analyst)
  Integration:                      $5K one-time (request-system hook)
  Training:                         $2K one-time
  Year 1:                           ~$32K - $72K
  Year 2:                           ~$20K - $60K
  Year 3:                           ~$20K - $60K
  3-year TCO:                       ~$72K - $192K

6. Quantified value

  Hours saved per inconclusive case: 4 - 16 hours of reverse engineering
                                     avoided per case
  Inconclusive volume (last 6 months): N cases
  Annualized hours saved:           N * (4 - 16) / 6 * 12
  SLA improvement on T3/T4: median 2 - 4 days
  Examiner-evidence narrative: dual-engine coverage on every T3+ item

7. Success metrics

  Day 90: integrated with request system; used on >= 80% of T3/T4
          items; documented detonation-profile coverage
  Day 180: inconclusive-rate reduction >= 50%; analyst hours saved
          measurable; one or more cases resolved by the second engine
          that would otherwise have required RE

8. Dependencies

  IT: integration capacity (1 sprint).
  Authoritative request system admin: hook into IS task.
  Legal: review of vendor data handling.
  Procurement: standard SaaS contract.

9. Decision authority

  CISO (within delegated procurement threshold).

10. Decision

  [ ] Approve
  [ ] Defer to (date) with reason
  [ ] Reject with risk acceptance reference

Signature:                                Date:
```

---

## What this template prevents

- Procurement of tools that solve last year's problem.
- Procurement of tools without an operator (the most common failure mode - a license bought, never used).
- Procurement of tools without success criteria - making renewal an automatic decision rather than a renewed business case.
- Procurement of tools that duplicate something already in the stack (this is why Section 3 is mandatory).

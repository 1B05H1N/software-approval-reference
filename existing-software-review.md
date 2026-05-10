# Existing-Software Review and Baseline Sweep

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why this is a separate document

The intake workflow handles **new** software. Most organizations also need a one-time **baseline sweep** of what is already installed, plus a recurring path to review software that is approved but aging (EOL, unpatched, vague provenance, lost installer).

Without a baseline, the intake workflow looks defensible on paper while the environment still contains years of unvetted accumulation. The baseline closes that gap on a schedule the organization can sustain.

---

## Phase 0 - Discovery (Days 1 - 30)

Run the [inventory reconciliation playbook](inventory-reconciliation.md) once as a discovery exercise. Output:

- A canonical inventory table covering every endpoint and IdP source.
- A first-pass triage with Green / Yellow / Red counts.
- A prioritized list for the baseline waves below.

Do not try to clean up everything in Phase 0. The objective is visibility. The cleanup is Phase 1 - 3.

---

## Phase 1 - Baseline waves

Three waves over 90 days. The waves are ordered by risk class so the highest-impact cleanup happens first.

### Wave 1 (Days 30 - 60) - T3 / T4 by category

In scope:

- Drivers and kernel modules.
- Persistent agents (RMM, backup, monitoring, vulnerability scanning, patching).
- EDR, AV, and security agents not from your own catalog.
- Browser extensions across all approved browsers.
- Remote-access tools (RDP wrappers, TeamViewer, AnyDesk, Splashtop, ScreenConnect, etc.).
- IdP enterprise applications with delegated or application permissions to Mail, Files, Directory, or Customer data.

Treatment: full IS technical review and threat and detection review verdict per the standard procedures. inventory record created or updated. Allowlist updated.

### Wave 2 (Days 60 - 90) - T2 plus denylist violations and Red items

In scope:

- Anything on the internal denylist or on the [Microsoft Vulnerable Driver Blocklist](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules) or [LOLDrivers](https://www.loldrivers.io/).
- Unsigned binaries.
- New vendors not previously approved.
- Major-version software that has not had a recent review.

Treatment: full IS technical review; abbreviated threat and detection review unless the IS step finds something worth deeper scrutiny.

### Wave 3 (Days 90+) - T1 high-prevalence

In scope:

- High-prevalence approved software where the intent is to validate signing and confirm the inventory record is current.
- Anything not yet covered.

Treatment: bulk validate signing, hash, and approved inventory match. The lightweight tier-1 record is sufficient.

---

## Reviewing software that is already approved but aging

### EOL or unsupported

| Trigger | Treatment |
|---|---|
| Vendor EOL or no security patches | TPRM and business owner: replace, isolate, or exception with compensating controls and a sunset date |
| Vendor sold to a new entity | TPRM re-due-diligence; IS confirms signing identity and update channel |
| KEV-listed CVE in a bundled component | Targeted reassessment; patch or compensating control with sunset |

### Unknown or lost installer

| Trigger | Treatment |
|---|---|
| Approved at some point but original installer missing | Treat as T4 for the next review; require vendor re-source or rebuild package |
| Vendor no longer distributes that version | If still required, isolate; otherwise retire |

### No SBOM possible

| Trigger | Treatment |
|---|---|
| Closed-source installer that does not yield to Syft | Document the limitation; emphasize signing + sandbox + compensating monitoring; shorten the reassessment cycle |

### Major version jump

| Trigger | Treatment |
|---|---|
| New major version | Full delta review as a new T2 / T3 |

### Still needed for a regulatory or archive reason

| Trigger | Treatment |
|---|---|
| Required to read historical records | Read-only segment, no internet, jump host only, documented exception, sunset tied to data retention |

---

## How to review without re-running the full procedure on everything

The full procedure is heavy. For existing-software review at scale:

1. **Catalog matching first.** If the (publisher, product, family) maps to an existing Catalog ID, apply the catalog's required-evidence list rather than re-deriving it.
2. **Prior-review lookup.** If an Approved IS Review Record exists for the same SHA-256 or for the same (publisher, product, version), confirm scope is consistent and sign off as **Validated**. New record not required.
3. **Delta review for version drift.** New version of an approved item: review the changed components, dependency updates, and KEV/NVD diff. Do not re-run dynamic analysis from scratch unless the binary's behavioral surface changed.
4. **Bulk operations for T1.** Wave 3 items can be handled in batches (e.g., 50 at a time) provided the underlying signing chain and hash match the catalog reference.

---

## Grandfathered items

Some items will not be cleanly reviewable in the available time. The pragmatic answer is grandfathering - but not silent grandfathering.

A grandfathered item must:

- Be entered in the [exception register](templates/exception-register-entry.md).
- Have a documented compensating control (network isolation, monitoring, alerting on use).
- Have a sunset date no further out than 12 months by default.
- Be signed by the business owner and the CISO.
- Be reviewed quarterly by the CISO.

If the same item is renewed at sunset, the renewal requires fresh review, not a copy of the previous exception.

---

## Decommissioning at the end of a wave

For each item disposed during the baseline:

1. Remove from allowlist.
2. Push uninstall via the managed endpoint platform.
3. Retire the inventory record (or never create one for items that are denied outright).
4. Coordinate data destruction attestation if the vendor held organizational data.
5. SOC confirms removal in EDR telemetry.
6. Close the ticket with the disposition recorded.

---

## Outcomes

By Day 180, the organization should have:

- A complete and reconciled inventory.
- An exception register that captures every grandfathered item with a sunset date.
- A reduced allowlist drift and a measurable inventory integrity rate.
- Public evidence that the program closed real risk, not just produced documents.

What this looks like at the next examination: the regulator asks "tell me about software that was running here a year ago that you have no record of," and the answer is "here is the baseline sweep, here is the exception register, here is the disposition for every Yellow and Red item."

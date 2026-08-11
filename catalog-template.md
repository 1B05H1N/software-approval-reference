# Software Review Catalog

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## What the catalog is

The catalog is the index that the request system reads to decide which lanes apply, what evidence is required, and what reassessment cadence binds each request. Without it, every analyst rederives the same decisions and each request gets a slightly different treatment.

The catalog is opinionated by design. Edit it.

---

## ID schema

`SW-CAT-XXX` where `XXX` is a three-digit identifier. Each entry has:

- Title and description.
- Subtype (Application / Browser Extension / Driver / Persistent Agent / Mobile App / Script Package / Container Image / Firmware / IdP Enterprise App / Third-Party Furnished).
- Default risk tier (T1 - T4).
- Required stakeholder reviews (map to your org): examples below. Typical participants include technical security (often labeled IS), IT or platform operations, threat and detection alignment, vendor or third-party risk (TPRM), approved inventory program, Legal for contracts and data use, and executive or risk acceptance for high-tier items when policy requires it.
- Required evidence checklist.
- Reassessment cadence.
- Allowed deployment method.
- Authoritative basis for the gate.

---

## Starter entries

### SW-CAT-010 - Standard desktop productivity (major vendor)

| Field | Value |
|---|---|
| Description | Microsoft 365 components, Adobe Acrobat, Zoom, etc., signed by an established EV publisher |
| Subtype | Application |
| Default tier | T1 |
| Stakeholder review | Technical security, threat and detection alignment, and inventory program; add TPRM when your vendor-risk matrix triggers (common for major publishers). |
| Evidence | Signing transcript, hash record, single sandbox run, abbreviated SecOps note, inventory record |
| Reassessment | Annual; on major version bump |
| Deployment | MDM or endpoint management platform managed |
| Basis | FFIEC AIO; Interagency TPRM 2023 if contract |

### SW-CAT-020 - Security or IT agent (persistent, privileged)

| Field | Value |
|---|---|
| Description | EDR, backup, monitoring, RMM, vulnerability scanner, patching agent |
| Subtype | Persistent Agent |
| Default tier | T3 |
| Stakeholder review | Full technical security and threat-and-detection lanes, TPRM, inventory program; add Legal and executive security approval for persistent privileged agents when your policy requires it. |
| Evidence | Full IS Review Record, dual sandbox run, SecOps verdict, TPRM file, inventory record, contract / DPA |
| Reassessment | Annual; every version bump |
| Deployment | MDM or endpoint management platform; staged rings |
| Basis | FFIEC Information Security; Interagency TPRM 2023; GLBA Safeguards |

### SW-CAT-030 - Browser extension (broad site access)

| Field | Value |
|---|---|
| Description | Any browser extension requesting `<all_urls>`, `cookies`, `webRequest`, `debugger`, `nativeMessaging`, `tabs`, `proxy`, `clipboardRead`, or `management` |
| Subtype | Browser Extension |
| Default tier | T3, escalates to T4 if `nativeMessaging` or remote-fetched code |
| Stakeholder review | Technical security, threat and detection, inventory program; add TPRM for vendor-backed extensions or regulated data flows; add executive security approval for escalated tiers (for example T4) per policy. |
| Evidence | Manifest review, JS audit, permission risk map, extension ID, pinned version, inventory record per (ID, version), publisher background |
| Reassessment | Every version change; annual minimum |
| Deployment | Enterprise browser policy by ID + version |
| Basis | FFIEC AIO; CCPA/CPRA where extensions touch customer data |

### SW-CAT-031 - Browser extension (limited scope)

| Field | Value |
|---|---|
| Description | Extension scoped to specific hosts and limited permissions |
| Subtype | Browser Extension |
| Default tier | T2 |
| Stakeholder review | Technical security, threat and detection, inventory program; add TPRM when the publisher is in scope for your vendor-risk program. |
| Evidence | Manifest review, permission map, inventory record per (ID, version) |
| Reassessment | Every version change; annual minimum |
| Deployment | Enterprise browser policy by ID + version |
| Basis | FFIEC AIO |

### SW-CAT-040 - Kernel driver / kernel-mode component

| Field | Value |
|---|---|
| Description | Any third-party driver loading at kernel level |
| Subtype | Driver |
| Default tier | T4 |
| Stakeholder review | Technical security, threat and detection, TPRM, inventory program; executive security approval is typical for kernel components. |
| Evidence | WHQL signing verification, HVCI compatibility test, Microsoft Vulnerable Driver Blocklist + LOLDrivers cross-check, RE notes if triggered, vendor CVE history |
| Reassessment | Every version change; annual minimum; on driver blocklist updates |
| Deployment | MDM or endpoint management platform; staged rings; rollback plan documented |
| Basis | FFIEC Information Security; CIS Control 2 |

### SW-CAT-050 - Third-party-furnished installer

| Field | Value |
|---|---|
| Description | Software delivered or installed by an external party under contract |
| Subtype | Third-Party Furnished |
| Default tier | T2 minimum; T3 if persistent agent, T4 if kernel |
| Stakeholder review | Technical security, threat and detection, TPRM, inventory program; Legal for contract and supplier terms. |
| Evidence | Vendor-supplied hash and signing identity, contract clause for change notification, IS Review Record, sandbox runs, inventory record |
| Reassessment | Annual; on every vendor-pushed version |
| Deployment | Documented; vendor change notification required |
| Basis | FFIEC Outsourcing; Interagency TPRM Guidance 2023 |

### SW-CAT-060 - Mobile application (managed)

| Field | Value |
|---|---|
| Description | iOS / Android applications managed via MDM |
| Subtype | Mobile App |
| Default tier | T2; T3 if accesses NPI/PI |
| Stakeholder review | Mobile-focused technical security, threat and detection, inventory program; TPRM when vendor-backed or paid distribution applies. |
| Evidence | App store listing review, manifest / Info.plist permission review, MDM configuration, mobile threat-defense posture |
| Reassessment | Annual; on major version |
| Deployment | MDM-managed app |
| Basis | FFIEC AIO; CCPA/CPRA |

### SW-CAT-070 - Script package (deployed at scale)

| Field | Value |
|---|---|
| Description | PowerShell / Python / shell deployed across managed endpoints with elevated context |
| Subtype | Script Package |
| Default tier | T2 - T3 by privilege |
| Stakeholder review | Technical security, threat and detection, inventory program; TPRM when procurement or contract is in scope. |
| Evidence | Source review, signing where supported, execution context, inventory record |
| Reassessment | Annual; on every change |
| Deployment | Configuration management with change control |
| Basis | CIS Control 2; FFIEC AIO |

### SW-CAT-080 - Container image (workloads)

| Field | Value |
|---|---|
| Description | OCI images pulled into your registries for workloads |
| Subtype | Container Image |
| Default tier | T2 - T3 by data class |
| Stakeholder review | Technical security, threat and detection, inventory program; TPRM for vendor base images or paid registry relationships. |
| Evidence | Image signing (Cosign), SBOM (Syft), vulnerability scan (Grype/Trivy), registry source |
| Reassessment | Annual; on every image rebuild |
| Deployment | Approved registry, admission controller |
| Basis | NIST SSDF SP 800-218; FFIEC AIO |

### SW-CAT-090 - Firmware

| Field | Value |
|---|---|
| Description | BIOS, BMC, network device firmware, security appliance firmware |
| Subtype | Firmware |
| Default tier | T3; T4 if security appliance |
| Stakeholder review | Technical security, threat and detection, TPRM, inventory program; executive security approval is typical for kernel components. |
| Evidence | Vendor signing attestation, change-window approval, rollback plan |
| Reassessment | Annual; on every advisory |
| Deployment | Documented change window |
| Basis | FFIEC AIO; CISA secure-by-design guidance |

### SW-CAT-100 - IdP enterprise application (SaaS OAuth)

| Field | Value |
|---|---|
| Description | SaaS application registered in the IdP (e.g., Entra ID) requesting delegated or application permissions |
| Subtype | IdP Enterprise Application |
| Default tier | T2; T3 if scopes include Mail, Files, Directory, Customer data |
| Stakeholder review | SaaS / IdP-focused technical security, threat and detection, TPRM, inventory program (record may be link-only); Legal for contracts and DPAs. |
| Evidence | App ID, publisher, scope inventory, consent state, contract / DPA, conditional access posture |
| Reassessment | Annual; on every scope change |
| Deployment | Admin consent only; no user consent for sensitive scopes |
| Basis | FFIEC Information Security; Interagency TPRM 2023; CCPA/CPRA |

### SW-CAT-110 - Open-source tool (no commercial vendor)

| Field | Value |
|---|---|
| Description | Open-source binary or library with no commercial support contract |
| Subtype | Application |
| Default tier | T2 |
| Stakeholder review | Technical security, threat and detection, inventory program; TPRM only when a support or vendor contract exists. |
| Evidence | Source repository link, hash from official release, signing if available, SBOM |
| Reassessment | Annual; on every major version |
| Deployment | Per platform |
| Basis | FFIEC AIO; NIST SSDF; OpenSSF guidance |

### SW-CAT-120 - Free SaaS (no contract, no NPI/PI)

| Field | Value |
|---|---|
| Description | Free-tier SaaS with no binding terms beyond standard ToS and no NPI/PI flow |
| Subtype | IdP Enterprise Application or external |
| Default tier | T1 |
| Stakeholder review | Lightweight technical security review, link-only inventory record; add TPRM if Legal identifies binding terms. |
| Evidence | Legal confirmation that ToS does not bind the organization for in-scope use; data-flow note |
| Reassessment | Annual |
| Deployment | Browser-only |
| Basis | GLBA Safeguards (negative confirmation) |

### SW-CAT-130 - AI/LLM-integrated SaaS

| Field | Value |
|---|---|
| Description | SaaS that calls or embeds an LLM, with data flowing to a model provider |
| Subtype | IdP Enterprise Application + AI |
| Default tier | T3; T4 if customer data flows to the model provider |
| Stakeholder review | Technical security with AI/LLM considerations, threat and detection, TPRM, inventory program (link-only acceptable); Legal for model-provider and data terms. |
| Evidence | Data flow diagram with named model provider, training-data and retention disclosure, OWASP LLM Top 10 mapping, autonomous-action inventory, DPA covering model provider as subprocessor |
| Reassessment | Annual; on every model-provider change or scope change |
| Deployment | Admin consent only; conditional access in place |
| Basis | FFIEC Information Security; CCPA/CPRA; NIST AI RMF; OWASP LLM Top 10 |

### SW-CAT-140 - Self-hosted model weights and inference runtime

| Field | Value |
|---|---|
| Description | Open-weights model file and the runtime that serves it |
| Subtype | Application + AI |
| Default tier | T3 |
| Stakeholder review | Technical security, threat and detection, inventory program; TPRM when model weights or runtime are under contract. |
| Evidence | Weights provenance and hash, model card, license, inference runtime IS Review Record, output-handling controls, quota / observability |
| Reassessment | Annual; on every weights or runtime change |
| Deployment | GPU host with documented isolation |
| Basis | NIST AI RMF; OWASP LLM Top 10; NIST SP 800-218A |

### SW-CAT-900 - Exception / grandfathered item

| Field | Value |
|---|---|
| Description | Existing software permitted to remain in use temporarily under documented exception |
| Subtype | Any |
| Default tier | Inherits from underlying type, minimum T2 |
| Stakeholder review | Executive security approval mandatory per policy, with technical security oversight; TPRM and inventory program as applicable. |
| Evidence | Exception register entry, compensating controls, sunset date (<= 12 months) |
| Reassessment | At sunset date; quarterly review by executive security or delegate |
| Deployment | As-is; isolation if practicable |
| Basis | All applicable |

---

## Catalog maintenance

- Quarterly review by catalog or program owners in collaboration with technical security, threat and detection alignment, TPRM, and IT or inventory administration.
- New IDs recorded with acknowledgment from your security leadership (title varies by org).
- Stakeholder review mapping changes go through your governance forum (for example: technical security, TPRM, IT or inventory administration, Legal when applicable).
- Deprecated IDs remain in document history for traceability and are marked `Retired - <date>`.

---

## Sign-off block (recorded on each request)

```
Catalog ID:                             Tier (assigned):
IS verdict:                             Date / Approver:
threat and detection review verdict:                    Date / Approver:
TPRM determination + verdict:           Date / Approver:
inventory program / record:             Date / Approver:
Legal verdict (if applicable):          Date / Approver:
Executive security approval (if required): Date / Approver:
Risk Committee notification (if required): Date sent / Acknowledged:
Effective approval date:
Conditions / compensating controls:
Next reassessment date:
```

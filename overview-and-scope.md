# Overview and Scope

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why this reference exists

Most small and mid-size organizations end up with the same software-intake gap:

- A request system exists, but approvals are advisory.
- Information Security review is sandbox-only, sometimes only by one analyst.
- Third-Party Risk Management gets called when someone remembers.
- Application Inventory Management is incomplete and rarely reconciled against what is actually installed.
- Browser extensions, drivers, and vendor-furnished installers route around the workflow entirely.
- Nobody has standing time to bring it all up to a defensible state.

The result is the same regardless of industry: an unknown amount of unvetted software running with unknown access to data, and an examiner or auditor finding waiting to happen.

This reference is the workflow, the tooling, and the records - built to use what you likely already pay for plus open-source tools - that closes the gap without buying a new platform.

---

## What is in scope

In-scope items, treated as software for this program:

- Commercial and open-source applications across Windows, macOS, Linux, iOS, Android.
- Browser extensions, plugins, add-ons, themes, bookmarklets in any browser approved for business use.
- Device drivers and kernel-mode components.
- Persistent agents (EDR, RMM, backup, monitoring, vulnerability scanning, patching).
- Software delivered or installed by external parties under contract - vendor-furnished installers, vendor-pushed updates, vendor-managed appliances.
- Mobile applications managed via MDM.
- PowerShell, Python, and shell scripts deployed at scale or with elevated privilege.
- Container images used in workloads.
- Firmware and embedded software on owned hardware.
- SaaS clients and OAuth-integrated SaaS applications registered in the IdP (e.g., Microsoft Entra ID enterprise applications) with delegated or application permissions.

Out of scope:

- Read-only public web sites accessed through a managed browser without installed components.
- Documented OS components shipped on the standard build.

---

## What this reference will not do for you

- It will not write your policy. It gives you a template and the regulatory hooks; your Compliance and Legal teams own the final language.
- It will not turn an advisory program into a gating program by itself. That requires CISO and business leadership willingness to make TPRM and inventory program gating, not advisory.
- It will not eliminate the need for human judgment. Every catalog entry, every tier assignment, and every exception still requires a named human approver.
- It will not solve a budget problem. If the program needs more analyst capacity than the organization will fund, you accept residual risk and document it.

---

## Operating model in one diagram

```
Requester
   |
   v
Intake (your ticketing or workflow system)
   |
   v
Pre-checks (hash denylist, KEV/NVD, driver blocklist, extension delisting, IdP app identifier)
   |
   +------------------+--------------------+--------------------+
   |                  |                    |                    |
   v                  v                    v                    v
IS technical    threat and detection          TPRM (if any         IT and inventory administration (if any
review          review verdict            trigger applies)     trigger applies)
   |                  |                    |                    |
   +------------------+--------------------+--------------------+
                              |
                              v
                  Decision consolidation (named owner)
                              |
                              v
                   Approved to Deploy / Denied / Hold
                              |
                              v
                   Deployment, monitoring, reassessment
```

The combined **threat and detection review** lane is one queue with three sub-checklists: threat intelligence, threat operations alignment, and detection coverage. A single reviewer may complete all three when capacity is constrained.

---

## How to read this reference

The documents form a stack:

1. **Policy / Standard / Procedure** - what and why, then mandatory specifics, then step-by-step.
2. **Catalog** - a per-software-class index of which lanes apply and what evidence is required.
3. **Templates** - the records each lane produces.
4. **Tools** - open-source scripts to capture evidence and reconcile inventory.
5. **Metrics and risk register** - what to report and what to acknowledge while the program matures.
6. **[Cryptography and integrity](cryptography-and-integrity.md)** - how hashes, TLS, signatures, and key handling fit intake evidence (with external references).

Skim the [README](README.md) and [DISCLAIMER.md](DISCLAIMER.md), then read the [Governance document](governance-policy-standard-procedure.md), then the [Intake and risk tiering](intake-and-tiering.md) document. Everything else is reference material you reach for when the request type calls for it.

---

## Authoritative references underpinning this reference

This reference is opinionated but anchored in published guidance:

- [FFIEC IT Examination Handbook](https://ithandbook.ffiec.gov/) - particularly the Architecture, Infrastructure, and Operations (AIO), Information Security, Outsourcing Technology Services, and Management booklets.
- [Interagency Guidance on Third-Party Relationships: Risk Management (June 2023)](https://www.federalreserve.gov/newsevents/pressreleases/files/bcreg20230606a1.pdf) issued by the Federal Reserve, FDIC, and OCC.
- [GLBA Safeguards Rule, 16 CFR Part 314](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314).
- [California Civil Code 1798.81.5](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.81.5), [CCPA/CPRA](https://oag.ca.gov/privacy/ccpa), [California Financial Information Privacy Act (CalFIPA)](https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=FIN&division=1.2.).
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework), [NIST SSDF SP 800-218](https://csrc.nist.gov/projects/ssdf), [NIST C-SCRM SP 800-161r1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final), [NIST AI RMF 100-1](https://www.nist.gov/itl/ai-risk-management-framework).
- [CIS Controls v8](https://www.cisecurity.org/controls).
- [OWASP SCVS](https://owasp.org/www-project-software-component-verification-standard/), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/).
- [OpenSSF SLSA](https://slsa.dev/), [OpenSSF Scorecard](https://github.com/ossf/scorecard).

If your organization is bound by additional frameworks - PCI DSS, HIPAA, NYDFS Part 500, NERC CIP, sector-specific guidance - graft them in at the catalog and TPRM-trigger level, not by replacing the workflow.

# Software Approval Reference

Practical patterns for **software intake**, **approval**, **inventory reconciliation**, and **ongoing oversight**, using mostly open-source tooling. Built for teams that need a defensible workflow without buying a new platform first.

This repository is a **companion** to [`appsec-prodsec-reference`](https://github.com/1B05H1N/appsec-prodsec-reference): that repo skews toward software you build; this one skews toward software you **bring in** (installers, extensions, drivers, agents, images, IdP-registered SaaS clients, and similar).

---

## Read first: disclaimer and limits

**Start here:** [DISCLAIMER.md](DISCLAIMER.md)

In short:

- This is **independent reference material** and a **personal project** - not an employer playbook, not a warranty, and **not** legal or compliance advice.
- **Nothing is guaranteed.** You use documents and tools **at your own risk**; the author disclaims liability to the extent permitted by law.
- **Not one-size-fits-all.** Adapt every workflow, field, and script to your sector, regulators, and internal approvals.
- Get **management and control-owner sign-off** (Security, Risk, Legal, Procurement, and others as applicable) before you treat any of this as binding.

If any of the above is a problem for you, **do not use** this repository.

---

## How to navigate (quick paths)

| If you want to... | Go to |
|-------------------|--------|
| Understand scope, limits, and philosophy | [Overview and scope](overview-and-scope.md) |
| Stand up policy / standard / procedure language | [Governance: policy, standard, procedure](governance-policy-standard-procedure.md) |
| Design intake forms and risk tiers | [Intake and risk tiering](intake-and-tiering.md) |
| Run a technical review on a package | [IS technical review runbook](is-technical-review-runbook.md) |
| One-shot EXE / MSI / extension triage (scripts) | [tools/REVIEW-PACKAGE.md](tools/REVIEW-PACKAGE.md) and [tools/README.md](tools/README.md) |
| Hashes, TLS, signatures, key handling (concepts) | [Cryptography and integrity](cryptography-and-integrity.md) |
| Fill in records | [templates/](templates/) (see [templates/README.md](templates/README.md)) |

**Suggested first read:** [Overview and scope](overview-and-scope.md), then [Governance](governance-policy-standard-procedure.md), then [Intake and risk tiering](intake-and-tiering.md). Everything else is reference you open when the request type needs it.

---

## Program documents (by theme)

**Foundation**

- [Overview and scope](overview-and-scope.md)
- [Governance: policy, standard, procedure](governance-policy-standard-procedure.md)
- [Intake and risk tiering](intake-and-tiering.md)
- [Cryptography and integrity](cryptography-and-integrity.md)

**Technical review lanes**

- [IS technical review runbook](is-technical-review-runbook.md)
- [Threat and detection review lane](threat-and-detection-lane.md)
- [Browser extension review](browser-extension-review.md)
- [Driver and kernel-mode review](driver-and-kernel-review.md)
- [Third-party furnished software](third-party-furnished-software.md)

**Governance and inventory**

- [TPRM and inventory gates](tprm-and-inventory-gates.md)
- [Inventory reconciliation across endpoint and identity tools](inventory-reconciliation.md)
- [Existing-software review and baseline sweep](existing-software-review.md)
- [AI and LLM considerations](ai-llm-considerations.md)
- [Metrics and risk register](metrics-and-risk-register.md)

**Templates (narrative / catalog style)**

- [Purchase justification template](purchase-justification-template.md)
- [Software review catalog](catalog-template.md)

---

## Tools

Executable helpers live under [`tools/`](tools/). They are **reference scripts**: read before you run, adapt to your environment, and follow [DISCLAIMER.md](DISCLAIMER.md).

- Index and runtime notes: [tools/README.md](tools/README.md)
- EXE / MSI / extension bundle: [tools/REVIEW-PACKAGE.md](tools/REVIEW-PACKAGE.md)

---

## Templates (forms and fields)

Structured blanks for tickets and systems: [`templates/`](templates/). Index: [templates/README.md](templates/README.md).

---

## Authoritative external sources (pointers only)

Citations are for **your** research, not a claim that this repo fully implements them:

- [FFIEC IT Examination Handbook](https://ithandbook.ffiec.gov/) (AIO, Information Security, Outsourcing, Management booklets).
- [Interagency Guidance on Third-Party Relationships: Risk Management (June 2023)](https://www.federalreserve.gov/newsevents/pressreleases/files/bcreg20230606a1.pdf).
- [GLBA Safeguards Rule, 16 CFR Part 314](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-314).
- [California Civil Code 1798.81.5](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.81.5), [CCPA/CPRA](https://oag.ca.gov/privacy/ccpa), [CalFIPA](https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=FIN&division=1.2.).
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework), [NIST SSDF SP 800-218](https://csrc.nist.gov/projects/ssdf), [NIST C-SCRM SP 800-161r1](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final), [NIST AI RMF 100-1](https://www.nist.gov/itl/ai-risk-management-framework).
- [CIS Controls v8](https://www.cisecurity.org/controls).
- [OWASP SCVS](https://owasp.org/www-project-software-component-verification-standard/), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/).
- [OWASP Dependency-Track](https://dependencytrack.org/), [OWASP CycloneDX](https://cyclonedx.org/).
- [OpenSSF SLSA](https://slsa.dev/), [OpenSSF Scorecard](https://github.com/ossf/scorecard).
- [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), [NIST NVD](https://nvd.nist.gov/).
- [NIST FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/final), [NIST SP 800-131Ar2](https://csrc.nist.gov/pubs/sp/800/131/ar-2/final), [NIST SP 800-52 Rev. 2](https://csrc.nist.gov/pubs/sp/800/52/rev-2/final), [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final), [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280), [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446).
- [Microsoft driver blocklist (Learn)](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules), [LOLDrivers](https://www.loldrivers.io/).

---

## Open-source tools mentioned in the docs

- [Syft](https://github.com/anchore/syft), [Grype](https://github.com/anchore/grype), [Trivy](https://github.com/aquasecurity/trivy), [OSV-Scanner](https://github.com/google/osv-scanner)
- [Cosign](https://github.com/sigstore/cosign), [Ghidra](https://ghidra-sre.org/), [YARA](https://virustotal.github.io/yara/), [Detect-It-Easy](https://github.com/horsicq/Detect-It-Easy)
- [REMnux](https://remnux.org/), [Flare-VM](https://github.com/mandiant/flare-vm)

Paid tools are mentioned only where relevant; the narrative often assumes **zero** new license spend.

---

## Publishing

For tags, a clean `main` history, and avoiding accidental secret commits, see [PUBLISHING.md](PUBLISHING.md).

---

## License

**Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0).** See [LICENSE](LICENSE). Tool scripts follow the same license unless a file says otherwise.

---

## Contributions

Pull requests are welcome for clarity, factual fixes, and tooling that others can audit without a commercial license. By contributing, you agree your contribution can be licensed under the same terms.

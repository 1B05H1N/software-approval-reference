# IS Technical Review Runbook

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Tooling assumptions

This runbook assumes:

- One commercial dynamic-analysis sandbox is available (e.g., CrowdStrike Falcon Sandbox, Joe Sandbox, ANY.RUN, Hybrid Analysis commercial).
- An isolated analysis environment is available (REMnux, Flare-VM, or a hardened VM with snapshots).
- Free public services (e.g., the public VirusTotal community tier, Hybrid Analysis public) are **not** used unless Legal and Procurement have approved the institutional terms of service. Submissions to those services are not appropriate for material handled under regulatory regimes.
- Open-source tooling - Syft, Grype, Trivy, OSV-Scanner, Cosign, YARA, Detect-It-Easy, Ghidra - is permitted for installation in the analyst environment.

If you have only the sandbox today, that is fine; this runbook tells you what to add at zero license cost.

---

## Preconditions

Reject the request back to the requester if any of the following is missing or unverifiable. Do not start the time-box until inputs are complete.

| Required field | Acceptance criterion |
|---|---|
| Business owner and cost center | Present, valid employee |
| Vendor legal name | Matches the Legal entity record where TPRM is in scope |
| Product name and version | Specific (no "latest"), semantic where possible |
| Source URL | Vendor-controlled domain |
| Installer or signed download link | Reachable; digest matches |
| SHA-256 of installer | 64 hex characters; matches analyst-downloaded file |
| Platform | Windows / macOS / Linux / iOS / Android / Browser / Cloud / Container |
| Scope and user count | Specific |
| Data classification touched | Public / Internal / Confidential / Restricted |
| Admin rights required | Y/N |
| Network egress required | Y/N |
| Kernel/driver component | Y/N |
| Browser extension ID | Required for browser extension subtype |
| Catalog ID | One per request |
| AI/LLM-integrated | Y/N |

---

## Step 1 - Provenance and identity (15 - 30 minutes)

Context for digests, TLS, and signatures: [Cryptography and integrity](cryptography-and-integrity.md).

1. Confirm the download host matches a vendor-controlled domain pattern. Record any HTTP redirect chain.
2. Download a fresh copy to the analysis VM. Never analyze on a production endpoint.
3. Compute SHA-256:
   - Windows: `Get-FileHash -Algorithm SHA256 .\installer.exe`
   - macOS / Linux: `shasum -a 256 ./installer`
4. Compare to the requester-submitted hash. Mismatch -> deny and ask the requester to re-source.
5. Record: download host, redirect chain, file size, computed SHA-256, downloader identity, download time.

A reference helper for capturing all of the above in one pass: [`tools/compute-hash.sh`](tools/compute-hash.sh) and [`tools/compute-hash.ps1`](tools/compute-hash.ps1).

---

## Step 2 - Code signing verification (15 minutes)

### Windows (Authenticode)

```powershell
signtool verify /pa /v "C:\path\installer.exe"
```

Capture: subject CN, issuer CN, certificate serial, thumbprint, validity start and end, EV vs OV, timestamp counter-signature, revocation status.

### macOS

```bash
codesign -dv --verbose=4 /path/to/binary
spctl --assess --type execute --verbose /path/to/binary
```

Capture: TeamIdentifier, Authority chain, hardened runtime, notarization status.

### Linux

Signature support varies (RPM/DPKG GPG, AppImage signatures). Verify against the publisher's published GPG key when available; record the method.

### Decision rules

- Unsigned, ad-hoc signed, or self-signed: route to T4. Default deny unless a narrow business case is approved by the CISO.
- Revoked or expired certificate: deny.
- Recently issued certificate (<= 90 days) by an obscure CA: elevate to T3 minimum and consider reverse engineering.
- EV certificate by an established issuer with a long history: typical of T1/T2.

A reference helper that wraps both platforms: [`tools/verify-signing.sh`](tools/verify-signing.sh) and [`tools/verify-signing.ps1`](tools/verify-signing.ps1).

---

## Step 3 - Reputation and static reference (15 - 30 minutes)

1. Internal denylist and prior-review knowledge base lookup by SHA-256 and by product + version.
2. [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) search on the product and version, plus known major bundled libraries.
3. [NIST NVD](https://nvd.nist.gov/) keyword and CPE search.
4. Drivers: cross-check the [Microsoft Vulnerable Driver Blocklist](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/microsoft-recommended-driver-block-rules) and [LOLDrivers](https://www.loldrivers.io/) by file name, signing thumbprint, and known IDs.
5. Browser extensions: see [Browser extension review](browser-extension-review.md).

A reference helper: [`tools/kev-nvd-lookup.py`](tools/kev-nvd-lookup.py) wraps the NVD 2.0 API and the KEV JSON feed for quick CLI lookups.

---

## Step 4 - Static triage (tier-dependent, 30 - 90 minutes)

Performed in the analysis VM only.

1. PE / Mach-O / ELF basics:
   - Sections, entropy, packer indicators (Detect-It-Easy).
   - Imported APIs of interest (process injection, LSASS access, registry persistence, scheduled task creation).
   - Embedded resources and nested executables.
   - Strings: URLs, IPs, registry paths, command-line strings, developer paths, debug symbols.
2. SBOM generation when feasible:
   - Installers: `syft <artifact> -o cyclonedx-json`
   - Container images: `syft <image>`
   - Cross-scan with Grype, Trivy, or OSV-Scanner.
   - Flag KEV-listed CVEs.
3. YARA rules: scan with the [yara-rules](https://github.com/Yara-Rules/rules) baseline plus any internal rule set.
4. Document gaps explicitly when the artifact format prevents extraction (some custom installers do not yield to Syft).

A reference helper that runs Syft, Grype, Trivy, and OSV-Scanner in one pass and emits a single report: [`tools/sbom-and-scan.sh`](tools/sbom-and-scan.sh).

The relevant published reference for SBOM-driven verification is the [OWASP Software Component Verification Standard (SCVS)](https://owasp.org/www-project-software-component-verification-standard/), and the relevant supply chain framework is [SLSA](https://slsa.dev/) - neither is contractual, but both give you the vocabulary auditors recognize.

---

## Step 5 - Dynamic analysis (mandatory)

1. Submit the installer or executable to the approved sandbox.
2. Standard-user run, always required. Capture run ID.
3. Admin/privileged-context run when the installer requires elevation or when the binary is a service / agent / driver installer. Capture run ID.
4. From each report, capture and record:
   - Process tree (parent and child paths).
   - Filesystem changes by path (writes to system, program files, app data, startup folders).
   - Registry changes (Run, RunOnce, Services, Image File Execution Options).
   - Service creation and scheduled tasks.
   - Driver loads with signing identity.
   - Network destinations: domain, IP, port, protocol, DNS queries, TLS SNI, JA3 if available.
   - Behavioral indicators: process injection APIs, LSASS handle access, AMSI/ETW tampering, code-signing manipulation, persistence primitives, lateral-movement primitives.
5. Extract a clean IOC list for handoff to the threat and detection review lane.
6. If the sandbox returns inconclusive due to anti-VM, anti-debug, packer, or stalling code, escalate to T4 and consider reverse engineering.

If the sandbox is the only commercial tool you have, this is the highest-value step in the entire procedure. Treat the dual-run requirement as non-negotiable.

---

## Step 6 - False positive and inconclusive triage

For each detection or alert, classify and document:

| Class | Definition | Required documentation |
|---|---|---|
| TP | True positive | Specific behavior, supporting evidence, recommendation |
| FP | False positive | Reason (heuristic, packer, generic detection); cross-reference with the vendor's published hash if available |
| Unknown | Cannot resolve with current evidence | Hold or deny - never approve |

---

## Step 7 - Browser extension specifics

When the subtype is Browser Extension, in addition to steps 1 - 6, see [Browser extension review](browser-extension-review.md). The short version:

- Pull the manifest and the bundled JS.
- Map permissions to documented business need.
- Search bundled JS for `eval(`, `new Function(`, `chrome.scripting.executeScript`, and remote-fetched code.
- Confirm Manifest V3 (Chromium).
- Pin to a specific version in the enterprise allowlist; never wildcard.
- inventory record per (extension ID, version).

A reference helper: [`tools/extension-manifest-review.py`](tools/extension-manifest-review.py) parses a `manifest.json` and emits a permission risk map and JS scan.

---

## Step 8 - Driver specifics

When the subtype is Driver or kernel-mode component, in addition to steps 1 - 6, see [Driver and kernel-mode review](driver-and-kernel-review.md). The short version:

- WHQL-signed verification.
- HVCI / Memory Integrity compatibility test in a lab VM.
- Microsoft Vulnerable Driver Blocklist and LOLDrivers cross-check.
- Certificate age and EV status.
- Vendor's prior driver CVE history.
- IOCTL handler review with Ghidra when reverse engineering is warranted.

---

## Step 9 - Reverse engineering triggers

Reverse engineering is required when **any** of the following is true:

- Unsigned, ad-hoc signed, or signed by a recently issued certificate from an obscure issuer.
- Sandbox indicates packing, obfuscation, anti-debug, anti-VM, or stalling code.
- Beacon to an uncategorized or newly registered domain.
- Bundles drivers or kernel components with limited prior history.
- Closed-source from a low-reputation or individual developer.
- High count of reputable detections (when an approved second-opinion source is available).

Workflow:

- Isolated VM (Flare-VM, REMnux), snapshot before each run.
- Static disassembly with Ghidra.
- Dynamic analysis with debugger when the sandbox is insufficient.
- Network capture with TLS interception in the lab.
- Findings appended to the IS Review Record.

Reverse engineering is the most expensive step. Do not trigger it lightly; do not skip it when triggered.

---

## Step 10 - Decision and risk rating

1. Verdict: Approve / Approve with conditions / Deny.
2. Risk rating per the matrix in the [Standard](governance-policy-standard-procedure.md). Highest individual factor sets the floor.
3. Approver per the Standard.
4. Hand off to the threat and detection review lane with the standardized package described in [Threat and detection lane](threat-and-detection-lane.md).

The IS Review Record template is at [`templates/is-review-record.md`](templates/is-review-record.md).

---

## What you do not need to buy to do this well

- A second commercial sandbox. Useful at scale, not required at start.
- A commercial SCA / SBOM platform. Syft + Grype + Trivy + OSV-Scanner cover most of the value at zero license cost.
- A commercial extension-management product. Enterprise browser policy via Group Policy / Intune / Chrome Cloud Management / Edge Add-ons management is sufficient for most fleets.
- A reverse-engineering subscription. Ghidra is free and competitive with paid alternatives.

What you do need: time, an isolated analysis VM, and discipline.

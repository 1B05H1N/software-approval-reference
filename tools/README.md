# Tools

Open-source helpers used in the IS technical review and inventory reconciliation procedures. Scripts are deliberately small and dependency-light so they can be read end-to-end and audited.

> **Note:** Reference implementations only - **not** a product, **not** guaranteed safe for your data or environment, **not** one-size-fits-all. Read every script before you run it. Repository terms: [DISCLAIMER.md](../DISCLAIMER.md).

---

## Files

| Tool | Purpose | Runtime |
|---|---|---|
| [`review-package.py`](review-package.py) | One-shot bundle: hash, optional Authenticode, KEV/NVD, optional VT (hash-only), extension manifest review | Python 3.11+ (3.12+ recommended) |
| [`review-package.sh`](review-package.sh) | Runs `review-package.py` after loading `tools/.env` | bash |
| [`review-package.ps1`](review-package.ps1) | Same on Windows | PowerShell 5+ |
| [`REVIEW-PACKAGE.md`](REVIEW-PACKAGE.md) | Documentation for the review bundle | - |
| [`env.example`](env.example) | Copy to `tools/.env` for `NVD_API_KEY` / `VIRUSTOTAL_API_KEY` | - |
| [`virustotal-lookup.py`](virustotal-lookup.py) | VirusTotal file report by SHA-256 (no upload) | Python 3.11+ (3.12+ recommended) |
| [`compute-hash.sh`](compute-hash.sh) | SHA-256 of a file with provenance metadata | bash + coreutils |
| [`compute-hash.ps1`](compute-hash.ps1) | SHA-256 of a file with provenance metadata | PowerShell 5+ |
| [`verify-signing.sh`](verify-signing.sh) | macOS Authenticode-equivalent signature verification | bash + `codesign`, `spctl` |
| [`verify-signing.ps1`](verify-signing.ps1) | Authenticode signature verification | PowerShell 5+, `signtool` |
| [`kev-nvd-lookup.py`](kev-nvd-lookup.py) | CISA KEV and NIST NVD lookup by product / version / CPE | Python 3.11+ (3.12+ recommended) |
| [`extension-manifest-review.py`](extension-manifest-review.py) | Browser extension `manifest.json` permission risk map and JS audit | Python 3.11+ (3.12+ recommended) |
| [`sbom-and-scan.sh`](sbom-and-scan.sh) | Wrapper around Syft, Grype, Trivy, OSV-Scanner | bash, requires Syft / Grype / Trivy / OSV-Scanner installed |
| [`normalize-inventory.py`](normalize-inventory.py) | Normalize CSV exports from CrowdStrike, MDE, KACE, Lookout, Intune, Entra into the canonical schema | Python 3.11+ (3.12+ recommended) |
| [`reconcile-inventory.py`](reconcile-inventory.py) | Join the canonical inventory to the approved inventory register and emit Green / Yellow / Red triage | Python 3.11+ (3.12+ recommended) |
| [`intune-entra-export.ps1`](intune-entra-export.ps1) | Microsoft Graph pulls for Intune detected apps and Entra service principals | PowerShell 7+, Microsoft.Graph module |

---

## Dependencies the scripts assume

Free / open source:

- [Syft](https://github.com/anchore/syft) - `brew install syft` or `curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh`.
- [Grype](https://github.com/anchore/grype) - same install pattern.
- [Trivy](https://github.com/aquasecurity/trivy) - `brew install trivy` or [installer script](https://aquasecurity.github.io/trivy/latest/getting-started/installation/).
- [OSV-Scanner](https://github.com/google/osv-scanner) - `go install github.com/google/osv-scanner/v2/cmd/osv-scanner@latest` or [release binaries](https://github.com/google/osv-scanner/releases).
- Python 3.11+ standard library only for the helpers in this folder (no third-party packages); use 3.12 or newer when practical.
- PowerShell 5+ on Windows for `.ps1` helpers; PowerShell 7+ for the Graph script.

Optional:

- [Cosign](https://github.com/sigstore/cosign) for container image signing checks.
- [Detect-It-Easy](https://github.com/horsicq/Detect-It-Easy) for packer/compiler detection.
- [Ghidra](https://ghidra-sre.org/) for reverse engineering.

---

## Data handling caveats

These scripts query public services (CISA KEV, NIST NVD) and write local files. They do **not** upload binaries to public reputation services. If you adapt them to do so, route the change through Legal first.

Put API keys in `tools/.env` (see [`env.example`](env.example)) rather than on the command line when possible, so values are less visible in shell history and process listings.

See also [Cryptography and integrity](../cryptography-and-integrity.md) for hashes, TLS, and signing context.

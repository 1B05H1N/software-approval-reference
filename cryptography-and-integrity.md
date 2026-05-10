# Cryptography and integrity (software intake)

> **Note:** General education only. Not a substitute for your Legal, Crypto, or Security architecture standards. Not a warranty. See [DISCLAIMER.md](DISCLAIMER.md).

This section ties common intake tasks - file integrity, transport security, and code signing - to widely used public standards. It is general guidance for reviewers, not a substitute for organizational crypto standards or Legal review.

---

## What you are trying to prove

| Goal | Typical evidence | Why it matters |
|------|------------------|----------------|
| **Integrity** | Cryptographic digest of the artifact (for example SHA-256) matches a vendor-published or ticket-submitted value | Detects tampering in transit or wrong file version |
| **Authenticity (distribution)** | TLS to a vendor-controlled endpoint, sane certificate chain | Reduces drag-and-drop of malicious downloads |
| **Authenticity (binary)** | Valid code-signing signature, expected publisher, trusted chain, good revocation story | Binds the binary to an identity you can hold accountable |

---

## File digests (hashing)

- Use a **modern, widely accepted** cryptographic hash for inventory and tickets. **SHA-256** is the usual choice for file identification in this repo's tooling; it is specified in [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/final) (Secure Hash Standard).
- **Do not** treat a hash as secrecy or as proof of benign behavior. It is an integrity and correlation tool. A hash match only means the bits are the same, not that they are safe.
- When organizations deprecate older hash families for security-sensitive uses, follow your internal baseline and transitions such as [NIST SP 800-131Ar2](https://csrc.nist.gov/pubs/sp/800/131/ar-2/final) (approved algorithms and transitions).

---

## TLS and downloads

- Prefer **TLS 1.2 or TLS 1.3** for artifact download and metadata fetches. TLS 1.3 is defined in [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446). Federal and regulated environments often align TLS configuration with [NIST SP 800-52 Rev. 2](https://csrc.nist.gov/pubs/sp/800/52/rev-2/final) (TLS guidelines).
- Record the **final URL**, redirects, and certificate identity (SAN / CN) when disputes arise about provenance.

---

## Code signing and PKI

- **Windows Authenticode** packages use X.509 certificates. Reviewers should capture subject, issuer, chain, timestamp, and revocation posture. Microsoft documents the platform model in [Introduction to code signing](https://learn.microsoft.com/en-us/windows/win32/seccrypto/cryptography-tools) and related Win32 security/crypto topics.
- **X.509 certificate basics** (names, extensions, path validation) are specified in [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280). In practice, OS trust stores and vendor policies determine which roots are acceptable.
- **Apple notarization and hardened runtime** are part of the macOS software distribution model; use `codesign` and `spctl` as in the IS runbook and record notarization outcomes.
- **Linux** packaging varies (RPM/Debian GPG, project-specific signing keys). The principle is the same: verify with a **published key** and document the method.

---

## Key management (at a glance)

- API keys for NVD, VirusTotal, or other services are **secrets**. Store them in environment files or vaults, not in tickets, screen shots, or command history where avoidable.
- Organizational key-management practice is often aligned with [NIST SP 800-57 Part 1](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) (Recommendation for Key Management). Even if you are not implementing crypto, intake reviewers should **not** paste long-lived keys into shared documents.

---

## Supply chain and tooling hygiene

- Run triage scripts from a **known-good interpreter** (see `tools/README.md` for supported Python versions). Keep Python patched; standard-library HTTPS uses the platform trust store.
- When extracting **zip** archives for extension review, use tooling that **rejects path traversal** (zip slip). The reference scripts in this repo validate member paths before extraction.
- Prefer **hash-only** reputation lookups when policy allows, rather than uploading binaries to third parties, unless Legal approves the terms of service and data handling.

---

## Relationship to this repository's scripts

- `compute-hash.*` and `review-package.py` compute **SHA-256** for correlation and optional VirusTotal hash lookup.
- `verify-signing.ps1` / `verify-signing.sh` capture **signature** material suitable for the IS record.
- Optional HTTP calls (NVD, KEV, VirusTotal) use **HTTPS**; they do not replace download-path TLS verification you perform in the browser or with `curl`/PowerShell.

---

## Further reading (selected)

- [NIST Cryptographic Standards and Guidelines](https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines)
- [CAB Forum Baseline Requirements](https://cabforum.org/) (public trust TLS and signing ecosystem rules)
- [OWASP Software Component Verification Standard (SCVS)](https://owasp.org/www-project-software-component-verification-standard/) (verification expectations around components)

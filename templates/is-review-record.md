# IS Software Review Record (Template)

> **Note:** Example content only - not an official form for any company. Adapt fields to **your** request system and records schedule. See [DISCLAIMER.md](../DISCLAIMER.md).

---

```
IS Software Review Record

Request ID:                          Date:
Catalog ID:                          Risk tier:
Type: [App | Extension | Driver | Agent | Mobile | Script | Container |
       Firmware | SaaS | 3P-Furnished | AI-Integrated | Self-Hosted-Model]
Product:                             Version:
Vendor:                              Source URL:
SHA-256:

Code Signing
  Publisher CN:                      Issuer CN:
  Cert Serial:                       Thumbprint:
  Validity Start:                    Validity End:
  EV: Y/N                            Timestamped: Y/N
  Revocation status: clean / revoked / unknown
  Verdict: pass / concern / fail

Provenance
  Download host:
  Redirect chain:
  Hash match to requester submission: Y/N
  Notes:

Reputation
  Internal denylist hit: Y/N
  KEV findings:
  NVD findings:
  Driver blocklist / LOLDrivers (if applicable):
  Extension permissions reviewed (if applicable):
  Verdict: clean / concern / fail

Static
  Packed / obfuscated: Y/N
  High-risk imports / strings:
  SBOM reference (path or "not feasible"):
  CVEs (CVE-ID, CVSS, KEV?):

Dynamic - Sandbox
  Standard-user run ID:
  Admin run ID (if applicable):
  Persistence mechanisms:
  Network IOCs (count and reference):
  Behavioral findings of concern:
  Sandbox verdict:

Reverse Engineering
  Triggered: Y/N
  Tools used:
  Findings:

False Positive Triage
  Detections classified (TP / FP / Unknown):

AI/LLM Addendum (if applicable)
  Model provider(s):
  Deployment region:
  Training-data use (Y/N + scope):
  Retention policy:
  Subprocessors:
  OWASP LLM Top 10 mapping:
  Tool / function calling enabled (Y/N + tools):
  Autonomous-action inventory:
  Logging and rate-limit posture:

Risk Rating: Low / Medium / High / Critical
Decision: Approve / Approve with conditions / Deny
Conditions / Compensating Controls:
Approver:                            Date:
Next Review Date:
TPRM determination reference:
inventory record reference:
SecOps verdict reference:
Attachments: [sandbox PDFs, signing transcript, hash record, IOC list,
              KEV/NVD notes, RE notes, AI data-flow diagram if applicable]
```

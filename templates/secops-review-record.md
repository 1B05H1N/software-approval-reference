# SecOps Review Record (Template)

> **Note:** Example content only. One record per request is a pattern, not a rule for every org. See [DISCLAIMER.md](../DISCLAIMER.md).

---

```
SecOps Review Record

Request ID:                          Date:
Catalog ID:                          Risk tier (proposed):
Product:                             Version:
Vendor:                              Code-signing CN:

Threat intelligence
  TI platform queries: [list]
  External references (with date): [list]
  Sanctions / geopolitical: [findings]
  Verdict: clear / concern / blocker
  Citations: [source, query date]

Operations alignment
  Threat priority alignment: [statement]
  Business-line context: [statement]
  Hunt hypotheses opened: [IDs]
  Verdict: acceptable / acceptable-with-monitoring / escalate /
           deny

Detection coverage
  Detection coverage by behavior class:
    Process ancestry:           covered / gap
    File writes:                covered / gap
    Registry persistence:       covered / gap
    Driver / kernel load:       covered / gap / N/A
    Outbound network:           covered / gap
    Credential / EDR tampering: covered / gap
  New content stories: [IDs]
  Suppression / monitoring plan (if applicable):
  Runbook updates: [link]
  Verdict: adequate / adequate-with-content / gap

Unified verdict: Approve / Approve with conditions / Hold / Deny
Conditions (if any):
SecOps reviewer:                     Date:
SecOps approver (lead):              Date:
```

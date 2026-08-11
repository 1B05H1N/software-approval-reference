# AI and LLM Considerations

> **Note:** Independent reference only. This is **not** one-size-fits-all, **not** any organization's official policy or standard, and **not** a warranty of fitness for any purpose. See [DISCLAIMER.md](DISCLAIMER.md).

---

## Why this is its own document

Most software requested in 2025 and 2026 either embeds an LLM, calls an LLM API, ships with an "AI assistant," or includes a SaaS-side "AI feature." The vendor often does not disclose this in the marketing copy. The data flows look like ordinary SaaS while routing customer prompts and uploaded documents to a model provider that may be a different legal entity, in a different jurisdiction, with a different retention policy.

Treating AI/LLM as an ordinary SaaS feature misses the questions that actually matter: where the prompt goes, whether it is used for training, whether the output is reliable enough for the use case, and how the LLM-integrated software handles untrusted input.

---

## Authoritative references

- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) - the working reference for LLM-specific risk classes.
- [OWASP AI Exchange](https://owaspai.org/) - broader AI security reference covering training, deployment, and lifecycle.
- [NIST AI Risk Management Framework (AI RMF 100-1)](https://www.nist.gov/itl/ai-risk-management-framework) and the associated [Generative AI Profile (NIST AI 600-1)](https://www.nist.gov/itl/ai-risk-management-framework/nist-ai-600-1-generative-ai-profile).
- [NIST SP 800-218A - Secure Software Development Practices for Generative AI and Dual-Use Foundation Models](https://csrc.nist.gov/pubs/sp/800/218/a/final).
- [Cloud Security Alliance AI Controls Matrix](https://cloudsecurityalliance.org/research/working-groups/artificial-intelligence) for cloud-hosted model deployments.
- For California: [CCPA/CPRA](https://oag.ca.gov/privacy/ccpa) regulations on automated decision-making and the [California AB 2013](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202320240AB2013) training-data disclosure requirements take effect on the timeline published by the California Privacy Protection Agency. Track CPPA rulemaking for the current state.

---

## Intake additions for AI/LLM-integrated software

Add the following to the [standard intake fields](intake-and-tiering.md#required-intake-fields) when "AI/LLM-integrated" is true.

| Field | Why it matters |
|---|---|
| Model provider(s) | The actual processor of prompts and documents - often distinct from the SaaS vendor |
| Model deployment region | Data residency and cross-border transfer concerns |
| Training-data use | Whether prompts, completions, or uploads are used to train the provider's models |
| Retention policy | How long prompts and completions are stored on the provider's side |
| Subprocessor disclosure | Cascade through model provider, hosting provider, vector store, embedding provider |
| Use case category | Internal productivity / customer-facing / decisioning / code generation / compliance |
| Decisioning role | Advisory only / human-in-the-loop / autonomous |
| Prompt and completion logging | Where logs go, how long they are retained, who can read them |
| Tool / function calling enabled | Whether the model can invoke tools (file system, web fetch, internal APIs) |
| RAG sources | Internal data sources the model can read |
| Input source | Trusted (internal users) / mixed / untrusted (customers, public web) |

---

## Risk classes worth calling out (OWASP LLM Top 10 mapped to intake)

The OWASP list is the working language. Use it in the IS Review Record.

| OWASP class | What to look for |
|---|---|
| LLM01 Prompt Injection | Untrusted input concatenated into the prompt; tool calls invoked from user content; no isolation between system and user prompts |
| LLM02 Sensitive Information Disclosure | Prompts containing customer PII; completions echoing other tenants' data; no PII redaction on the way in |
| LLM03 Supply Chain | Model weights, base images, and adapters from unverified sources; no signing or attestation |
| LLM04 Data and Model Poisoning | Public datasets used for fine-tuning without provenance; user-supplied training data |
| LLM05 Improper Output Handling | Model output passed to a shell, SQL engine, or browser without sanitization |
| LLM06 Excessive Agency | Tool calls with broad scope; agents that can write files, execute code, or transfer money without confirmation |
| LLM07 System Prompt Leakage | System prompt containing secrets, jailbreak instructions, or sensitive policy that is recoverable by the user |
| LLM08 Vector and Embedding Weaknesses | Cross-tenant leakage in shared vector stores; metadata-based exfiltration |
| LLM09 Misinformation | Model used as the source of truth for decisioning without human verification |
| LLM10 Unbounded Consumption | No rate limit, no spend cap, no per-user quota - recipe for cost and DoS |

---

## What to add to the IS technical review

When "AI/LLM-integrated" is true, in addition to the standard runbook:

### Step A - Data flow

1. Document the actual data flow: user -> SaaS -> model provider -> response -> SaaS -> user. Include the regions and the legal entities at each hop.
2. Confirm whether prompts and uploads are used for training. The vendor's default may be on; the enterprise tier may be off; the API surface may differ from the UI.
3. Confirm retention. "We do not store prompts" and "we store prompts for 30 days for abuse detection" are different answers - both happen in the wild.
4. Confirm subprocessor disclosure for the model provider and any embedding / vector / hosting providers.

### Step B - Prompt-injection surface

1. Identify untrusted input that reaches the prompt. Examples: customer chat input, document uploads, web pages fetched via tool calls, email content processed by an "AI summary" feature.
2. Determine whether the application separates system instructions from untrusted input (e.g., dedicated system messages vs concatenated string templating).
3. If tool calling is enabled, identify which tools the model can invoke and what those tools can do. A "fetch URL" tool plus untrusted input plus internal endpoints is data exfiltration as a feature.

### Step C - Output handling

1. Where does model output go? If into a shell, SQL engine, or HTML page without sanitization, the application is one prompt injection away from a security incident.
2. Confirm output validation, allowlisting, or human review before privileged actions.

### Step D - Excessive agency

1. List the actions the AI feature can take autonomously.
2. For each action with material impact (file system writes, network calls to internal hosts, money movement, data deletion, identity changes), require human-in-the-loop confirmation.

### Step E - Logging and observability

1. Confirm prompt and completion logs are retained for incident response, with appropriate access controls.
2. Confirm the SOC has detection content for unusual prompt patterns and unusual model behavior (e.g., tokens-per-user spike).
3. Confirm rate limits and spend caps are enforced at the gateway, not at the model.

---

## What to add to the TPRM determination

The TPRM matrix already triggers on subprocessors and DPAs. AI-integrated SaaS adds:

- The model provider as a named subprocessor (the SaaS vendor's contract with the model provider becomes part of the diligence).
- Training-data use as a DPA addendum.
- Output-quality and acceptable-use clauses for use cases that touch customers.
- For California-residing customer data: compliance with CCPA/CPRA automated-decision-making rules as they finalize and with [California AB 2013](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202320240AB2013) training-data disclosure where the vendor trains models on customer data.

---

## Self-hosted models

Self-hosting (e.g., a quantized open-weights model running on an internal GPU host) sidesteps the data-egress concern but introduces its own intake surface:

| Concern | Treatment |
|---|---|
| Model weights provenance | Treat the weights file as a software artifact: source URL, hash, signing where the publisher provides it; flag when only a hash on a vendor-controlled CDN is offered |
| Inference runtime | Treat as a normal application (Ollama, vLLM, llama.cpp, TensorRT-LLM): full IS technical review |
| Model card and license | Confirm acceptable use license and any commercial-use restrictions |
| Output handling | Same as hosted: sanitize, validate, restrict autonomous actions |
| Cost and capacity | Quotas at the gateway, not at the application |

The model file itself is software - generate an SBOM-equivalent attestation (publisher, weights hash, training-data card if available, license) and store it with the inventory record.

---

## AI assistance in the security workflow itself

The temptation is to use an LLM to summarize sandbox reports, draft IS Review Records, or explain manifests. That is fine when bounded; it is dangerous when used as the source of truth.

Practical guardrails:

1. The reviewer reads the underlying evidence; the LLM does not replace reading the sandbox report.
2. LLM-drafted text is treated as a starting draft; the reviewer is responsible for the record.
3. Do not paste customer data, vendor-confidential material, or proprietary IOCs into a public LLM. If the organization runs an internal LLM with appropriate data controls, use that.
4. Disclose AI assistance on the record where it materially shaped the output (e.g., "decompilation explanation drafted with internal LLM, verified by reviewer").

---

## What good looks like

For an AI-integrated SaaS approval, the IS Review Record contains:

- The actual data flow diagram, with legal entities and regions named.
- The OWASP LLM class(es) the application is most exposed to and how they are mitigated.
- The list of tools the model can invoke (or "none").
- The autonomous-action inventory (or "none - advisory only").
- The logging and rate-limit posture.
- The TPRM determination citing model provider as a subprocessor.
- The inventory record for both the SaaS and the IdP enterprise application registration.

For a self-hosted model approval:

- Weights provenance, hash, and license.
- Inference runtime IS Review Record.
- Output-handling controls.
- Quota and observability posture.

The point is the same as the rest of this reference: the program does not need to be perfect. It needs to be specific enough that you can answer the question "what did you actually approve and on what basis?" without hand-waving.

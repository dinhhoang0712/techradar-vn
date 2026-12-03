# Updated cost and request estimate

Prepared 2026-12-04. The user constraint sets API spend to **$0.00** and forbids paid usage. No provider calls were made for this checkpoint. API execution is disabled pending review.

Groq's public GPT-OSS 120B model page lists token prices, but they do not apply to the permitted Free Plan budget calculation. They are explicitly excluded here. The planned acceptable API spend is zero; if any action could incur a charge, it must not execute.

| Work | Planned requests | API spend cap | Current execution |
|---|---:|---:|---|
| Research engineering pilot, 6 development questions × 6 variants | 36 maximum | $0.00 | Not authorized/run; ground truth and account quota unresolved |
| 12-question full development run × 6 variants | 72 | $0.00 | Not authorized/run |
| 48-question held-out run × 6 variants × one repeat | 288 | $0.00 | Prohibited at this checkpoint |
| Optional repeats 2–3 | 576 additional | $0.00 | Not planned or authorized |
| RAGAS judge calls | variable | $0.00 | Not run; batch/sample design and quota not reviewed |

The practical API allocation for this checkpoint is **0 requests**. Public Free Plan limits are not an account quota guarantee. See `RATE-LIMIT-CONFIG.json`; all account-specific limits and remaining values are null, and `api_calls_enabled` is false. Any future generation under a genuinely free plan must be confirmed as no-charge before execution, and must remain within live organization limits. Local retrieval, embeddings, SQL, clustering preparation, and statistical work have no API spend, but may still require compute/resource review.

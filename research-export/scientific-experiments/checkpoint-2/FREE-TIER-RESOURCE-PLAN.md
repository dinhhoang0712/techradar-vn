# Groq Free Tier resource plan

**Checkpoint state: PREPARATION ONLY — API calls prohibited.** Prepared 2026-12-04 (Asia/Saigon). Maximum API spend is **$0.00**.

## Provider and model

- Provider: Groq API Free Plan only.
- Requested model: `openai/gpt-oss-120b`.
- Groq's public model directory lists this model and its model page advertises reasoning support. This is public catalog availability, not proof that the model is enabled for this particular organization or that a request will return useful content.
- The model page describes low/medium/high reasoning modes. `reasoning_effort=low` is therefore a candidate setting for a future isolated check; this checkpoint did not send a request to validate API parameter compatibility or output behavior.
- Do not switch model, provider, tier, account, or key within this experiment. A model change requires a separately identified experiment and review.
- No API request, model-list request, authentication check, or generation smoke test was made for this checkpoint.

## Public quota reference and account uncertainty

The Groq public Free Plan table currently lists 30 requests/minute, 1,000 requests/day, 8,000 tokens/minute, and 200,000 tokens/day for this model. These are planning reference values only. Groq says exact organization limits can vary and must be checked in the account's Limits page. This workspace has not verified that page; the account's effective quota, remaining quota, reset time, and any organization-specific input/output token sub-limits are **UNKNOWN**.

Until the local operator records the account's current Limits-page values in a sanitized checkpoint, the runner must fail closed. No request may be inferred as safe from public defaults alone.

## Planned request envelope (not authorization to run)

The approved research design remains 60 candidate questions, 12 development, 48 held-out, six variants A–F, and one repeat for the primary benchmark. This checkpoint does not authorize the full run or any provider calls.

| Scope | Questions | Variants | Maximum generation rows |
|---|---:|---:|---:|
| Development engineering pilot | 6 (one per category) | 6 | 36 |
| Full development set | 12 | 6 | 72 |
| Held-out primary run | 48 | 6 | 288 |
| Held-out runs 2–3, only if separately approved and quota permits | 48 | 12 additional | 576 additional |

One row means at most one generation request. Retries are disabled by default. A quota/authentication error is checkpointed and halts the run. No key rotation or multiple-key use may be used to work around quota. The first eligible work after human ground-truth review is a single bounded six-question pilot, only after the operator independently confirms the account is on Free Plan, supplies the sanitized account quota values locally, and grants the required run approval.

## Local computation

Keep embedding, vector and graph retrieval, SQL analytics, reranking, clustering preparation, metrics, statistics, and plots local. Do not use Groq as a judge where a deterministic/local metric can answer the question. RAGAS work must be split into predeclared small batches and remain disabled until its sample design and request budget are reviewed.

The host inventory in the prior preflight reports 15.71 GiB RAM, 4 GiB VRAM, with less than 1 GiB free RAM at that time. No new heavy local workloads are planned in this checkpoint. Refresh resource measurements before a clustering fit or large local evaluation.

## Stop conditions

Stop and preserve the checkpoint if the account is not confirmed Free Plan, any effective quota field is missing, remaining quota is insufficient, the response reports 429/`Retry-After`, the response reports authentication/billing problems, output is empty, the model/config fingerprint differs, or a corpus checksum changes. Never silently resume against changed inputs.

## Sources

- Groq Rate Limits, including Free Plan table, organization-specific limits caveat, response headers, and `Retry-After`: https://console.groq.com/docs/rate-limits (checked 2026-12-04).
- Groq supported models: https://console.groq.com/docs/models (checked 2026-12-04).
- GPT-OSS 120B model page: https://console.groq.com/docs/model/openai/gpt-oss-120b (checked 2026-12-04).

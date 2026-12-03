# EXP-03 request and cost estimate

**Status: planning estimate; no OpenAI requests sent during the latest refresh and no spend from that refresh incurred.**

The latest redacted root `.env` and RAG container checks select provider `openai`, model `gpt-6.2-sol`, and a shared output-token limit of 1,024. The research pilot further caps each generation response at 256 tokens. A key is present, but the key previously pasted into chat is considered exposed and its replacement status is unknown. No OpenAI authentication, account quota, billing state, or model access was queried. The partial Groq run remains a separate historical run.

The RAG evaluation path issues one answer-generation request per question per variant when the provider is called once, before any optional judge calls. Therefore:

| Stage | Questions | Variants | Generation requests |
|---|---:|---:|---:|
| Engineering pilot, one per category | 6 | 6 | 36 |
| Full development subset | 12 | 6 | 72 |
| Held-out main run, one repeat | 48 | 6 | 288 |
| Held-out main run, three repeats | 48 | 6 | 864 |

The 36-call development pilot uses a research runner with one attempt per row. Counts for ordinary service use are lower bounds if retryable failures trigger retries. RAGAS judge requests are additional and variable by answer length/claim count; embedding and reranker inference are local according to the current service design, but consume host resources.

OpenAI's published standard rates observed on 2026-12-03 for `gpt-6.2-sol` are $2 per million uncached input tokens and $10 per million output tokens. These rates establish a planning bound, not account access, available credits, or a quote; no usage was sent. The output-only maximum under the pilot's 256-token cap is:

| Run | Planned calls | Output cap | Output-only upper bound |
|---|---:|---:|---:|
| Engineering pilot | 36 | 256 tokens/call | $0.09216 |
| Full development subset | 72 | 1,024 tokens/call | $0.73728 |
| Held-out main run, one repeat | 288 | 1,024 tokens/call | $2.94912 |
| Held-out main run, three repeats | 864 | 1,024 tokens/call | $8.84736 |

The development pilot uses a 256-token cap; full-run rows above use the shared service cap of 1,024 tokens per answer. These are output-only caps and exclude all input tokens, retries, RAGAS judge calls, possible cached-input handling, and provider/account-specific terms. Actual total cost therefore remains **UNKNOWN** until token usage is measured and the account's applicable rates/credits are checked. The pilot runner records response usage when the provider returns it. The user approval checkpoint applies before the full benchmark; it does not replace the requested engineering pilot. Calculate actual generation cost as:

`generation_cost = Σ(input_tokens × input_rate + output_tokens × output_rate) / 1,000,000`

Add judge cost separately using measured judge tokens and rates. A pilot must record actual usage from provider response metadata. No full held-out run should proceed until the user reviews this request count and total-dollar estimate.

Rate source: official OpenAI API pricing documentation, checked 2026-12-03. Prices may change; refresh them when the pilot budget is prepared.

## Groq retry checkpoint (2026-12-03)

A separate OpenAI attempt was later recorded in `pilot-results.jsonl`: 20/36 rows, 19 quota errors, one abstention, and no token usage metadata. It does not provide a measured cost. The next requested run is a new Groq run and must have its own result file and manifest.

The planned Groq development pilot is 6 HUMAN_REVIEWED questions × 6 variants = 36 requests, one attempt per row, with a 256-token output cap. The historical Groq pilot reported 54,601 input and 4,698 output tokens across 19 responses with usage metadata. If the new run has similar average usage, that projects to about 103,454 input and 8,901 output tokens. Using the current Groq GPT-OSS 120B listed rates of $0.33/M input and $0.71/M output, this historical-volume projection is approximately $0.0405; output-only maximum at the 256-token cap is approximately $0.00655. Input usage is not hard-capped by this output cap, so $0.0405 is a planning estimate, not a guaranteed maximum. Recalculate using actual response usage before any larger run.

The current model ID `openai/gpt-oss-120b` is listed by Groq as available. The research runner uses Groq's OpenAI-compatible chat endpoint and disables SDK retries to preserve the 36-request bound. Rates and availability were checked against the official Groq supported-models documentation on 2026-12-03: https://console.groq.com/docs/models. Recheck before execution.

On 2026-12-04, the first authentication smoke request returned HTTP 401. A second one-request smoke returned HTTP success with model `openai/gpt-oss-120b` and 78 input / 8 output tokens, but empty message content. This confirms credential acceptance, not usable answer generation. These were direct connectivity checks, not RAG pilot rows. The credential was not written to `.env`; the root configuration still selects OpenAI. No account charge was independently measured.

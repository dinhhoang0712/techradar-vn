# Software remediation status

**Checkpoint status: defects specified; no tests were run and no production code/configuration changed.**

## RAG pilot runner

Inspected `EXP-03/run_rag_pilot.py`. Required changes before any pilot:

- Require `LLM_PROVIDER=groq` and exact model `openai/gpt-oss-120b`; fail closed if any other value is configured.
- Reject a missing/unverified Free Plan limit snapshot and preserve `concurrency=1`.
- Read and store only approved rate-limit response headers, never authorization headers or `.env`.
- Set `EMPTY_OUTPUT` when parsed message content is null/blank; preserve `finish_reason`, usage, reasoning token fields when supplied, response content state, and request timestamp. HTTP success alone is not generation success.
- Preserve the actual candidate `expected_answer` and `review_status`; do not hard-code null or `HUMAN_REVIEWED`.
- Distinguish `GENERATED`, `ABSTAINED`, `EMPTY_OUTPUT`, authentication, quota, rate-limit, parse, retrieval, and provider errors.
- Save retrieved evidence IDs and sanitized context actually sent to the prompt per branch. Avoid exporting raw source text/PII.
- Remove implicit adaptive routing from fixed variants and record selected, executed, successful, and non-empty branches independently.
- Add atomic per-row checkpointing and config/corpus checksums. Resume only verified completed rows.
- Stop on 401/403/429/`Retry-After`, unknown quota, or empty output; no retry/key switching/provider fallback.
- Manifest status must reflect partial/failed rows and exact ground-truth state.

The runner currently allows OpenAI, treats every non-exception pipeline result as `SUCCESS`, writes `expected_answer: null`, marks the manifest ground truth `HUMAN_REVIEWED`, does not checkpoint a resumable run manifest, and does not save provider finish reason or rate-limit headers. It is not eligible for execution.

## Other suites

Carry forward existing EXP-01 baseline. Do not loosen assertions or delete tests. Prior reports show RAG test blockers, Maven unavailable/integration setup gaps, and Ruff unavailable/findings. Remediation requires dependency/environment setup and isolated fixtures; it was not attempted in this checkpoint.

## Change reference

No source patch was applied in this checkpoint. See `SOURCE-CHANGES.patch` for the explicit no-change record. Validation is design-only; the separate tests in `VARIANT-ISOLATION-TESTS.md` remain unexecuted.

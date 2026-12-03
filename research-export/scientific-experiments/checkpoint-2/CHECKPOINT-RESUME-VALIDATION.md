# Checkpoint and resume validation

**Status: DESIGN REVIEWED; executable resume validation NOT RUN.** No benchmark, test, or API call was executed.

## Resume contract

Each run must create a manifest before its first row and atomically update it after each question/variant. Each result row is flushed before advancing. State is keyed by `(question_id, variant, repeat_id)` and includes a unique run ID, start/completion timestamps, provider/model, outcome, usage, response metadata, and configuration fingerprint.

On restart, resume only rows whose result record parses, has a terminal valid outcome, matches the run ID/configuration fingerprint, and has a corresponding checksum-valid manifest. A partially written final line is quarantined and never counted as complete. Valid completed rows are not reissued. A changed corpus, candidate set, model, prompt, variant, parameters, or runner version creates a new experiment/run; no silent merge.

## Snapshot and configuration checks

Before resume, recompute SHA-256 for:

- the frozen corpus manifest and each referenced export;
- the 60-question benchmark and 12-question development split;
- the variant definitions and prompt template;
- rate-limit configuration, runner source revision, and dependency lock;
- existing result JSONL and run manifest.

Any mismatch stops resume. A new run ID and explicit deviation record are required. Checksums must not include `.env`, keys, personal data, database dumps, or raw retrieved text.

## Row-state vocabulary

`PENDING`, `GENERATED`, `ABSTAINED`, `EMPTY_OUTPUT`, `AUTH_ERROR`, `QUOTA_ERROR`, `RATE_LIMITED`, `PROVIDER_ERROR`, `RETRIEVAL_ERROR`, `PARSER_ERROR`, `INTERRUPTED`.

Only non-empty, parsed answers are `GENERATED`. An empty response is `EMPTY_OUTPUT`, even when HTTP status is 200. An explicit abstention is `ABSTAINED`. Neither empty output nor any error can be counted as success.

## Rate-limit resume

Record response headers without authorization/request headers. On 429, preserve the response status, sanitized error, header values, and provider `Retry-After`, checkpoint the run, and stop. Do not sleep/retry inside the same row automatically. Resume requires a later operator action after the stated reset and a refreshed, sanitized remaining-quota observation. On 401/403, stop without retry. Do not switch keys or use another provider.

## Validation evidence

This is a specified protocol, not a claim that code has passed it. Required isolated tests are listed in `VARIANT-ISOLATION-TESTS.md`. They have not been run. `run_rag_pilot.py` currently lacks resume state, checksum gating, structured response/header capture, empty-output distinction, and Free-Plan-only enforcement; therefore it is **NOT RESUME-READY**.

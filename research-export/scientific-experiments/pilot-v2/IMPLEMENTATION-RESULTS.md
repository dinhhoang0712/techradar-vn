# Pilot V2 integration fixes

Prepared 2026-12-04. This folder contains the corrected research-only runner and its offline regression evidence. Checkpoints 1–3 are unchanged.

## Changes implemented

- `run_rag_pilot_v2.py` now passes the async retriever through `run_rows`, which awaits it on one event loop for the entire run. Async database pools and Neo4j driver are reused on that loop. Adapter dependencies can be injected for isolated integration tests.
- Corpus identity now comes from `fingerprint_sha256` in the actual Checkpoint 3 corpus manifest. It is no longer the hash of the manifest JSON. Ground-truth rows and run manifests use this component fingerprint.
- The runtime gate reads `concurrency` from the actual top-level rate-limit configuration. The shipped config remains locked: API calls disabled, account limits unknown, and pilot unapproved.
- Before resume/start, after each six-variant question batch, and at run completion, the runner recomputes read-only PostgreSQL and Neo4j component checksums, including a separate vector-index metadata checksum. A mismatch saves the partial checkpoint and stops. The databases are checked in their own read-only transactions; cross-database atomicity is not claimed.
- Retrieval stages and generation use `time.perf_counter()`. Each row records sequential end-to-end latency and the adapter's retrieval, selection, rerank, and prompt stages where applicable. Cold start and model warmup remain null because they were not measured. These values do not represent the production pipeline's parallel latency.
- Prompt builder inspection and an integration test confirm it displays only the latest analytics row per technology. The SQL retriever's default six-month date window can include both July and December 2026 on the current corpus, but the prompt drops July. SQL-01's two-month comparison is therefore not supported end to end; no variant-specific workaround was added.
- Branch accounting retains selected, executed, successful (including empty), and non-empty branches separately. Prompt/context sanitization redacts email, phone, API-key-like strings, and JWT-like tokens before generation and artifact capture.
- Quota estimates use UTF-8 byte length with 25% headroom plus the output cap, rather than characters divided by four. The provider finish reason is saved and `length` marks completion truncation. Abstention cues are detected locally, with semantic correctness explicitly left for review.
- `PILOT-GROUND-TRUTH-REVISION.jsonl` revises the six rubrics without changing questions or marking any row human-reviewed. Its source and output SHA-256 values are recorded in `GROUND-TRUTH-REVISION-MANIFEST.json`.

## Validation

`python run_offline_tests.py`: 48 passed, 0 failed, 0 skipped. All provider responses and retrieval dependencies in the adapter dry-run are mocked; the dry-run completed 36 orchestration rows with zero network calls and no API key.

`python -m py_compile runner_core.py run_rag_pilot_v2.py fingerprint_corpus.py run_offline_tests.py prepare_ground_truth_revision.py tests/test_runner_core.py`: passed.

A fresh read-only PostgreSQL/Neo4j fingerprint was run and matched Checkpoint 3 (`c480c37bf2ade518a9e1ac0a5a37e07cf2d7a14939ce90ac20212d0b9a495b61`), including the vector-index metadata checksum. The runner's per-start/batch/end callback is regression-tested with injected matching and changed fingerprints; that callback was not exercised through a pilot run because the approval gates remain closed.

## Pilot state

No Groq request was made and API cost remains $0. The pilot remains locked because the six revised ground-truth rubrics still require actual user review and the shipped Free Plan/account-limit/pilot-approval fields remain false or unknown. No smoke test, 36-row pilot, held-out benchmark, or RAGAS run was performed.

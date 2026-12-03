# Checkpoint 3 implementation summary

Prepared 2026-12-04 (Asia/Saigon), following review of Checkpoint 2 commit `8678b38421e658d368539d4a573997a52c96b8da`.

## Implemented

- Added a V2 research runner and shared A–F orchestrator in `runner_core.py` and `run_rag_pilot_v2.py`.
- Enforced Groq-only, exact `openai/gpt-oss-120b`, zero-dollar budget, manually confirmed Free Plan, concurrency 1, no retries/fallback/model switching, and an explicit pilot approval gate. The account quota remains unknown; V2 rejects the current config before reading the LLM key or creating a client.
- Added per-row atomic checkpointing, SHA-256 result integrity, candidate/corpus/config fingerprint checks, in-progress state before provider submission, resume deduplication, and partial-run manifests.
- Added allowlisted rate-limit header parsing, RPD/TPM/TPD and remaining-budget tracking, 401/403/429 circuit stop, empty-output detection, finish/reasoning usage metadata capture, answer preservation, and sanitized exact prompt-context capture.
- Added fixed A/B/C and selector-driven D/E/F branch plans. A/B/C do not call the adaptive selector; C is a fixed all-retrieval comparator, not a separate legacy code path. Every variant uses the same retrieval/prompt/generation orchestrator.
- Added and ran 35 isolated mocked tests; all passed, with network/API calls set to zero in the harness.
- Captured six evidence-backed ground-truth drafts from PostgreSQL and Neo4j in read-only mode. No row was marked `HUMAN_REVIEWED`.
- Stream-hashed PostgreSQL, Neo4j, embeddings/vector metadata, benchmark inputs, prompt source and variant/runner configuration. Stored checksums only; did not save row payloads or a restorable database dump. Status is `FINGERPRINTED_NOT_FROZEN`.

## Validation result

- Offline tests: 35 passed, 0 failed, 0 skipped; command `python run_offline_tests.py`; report duration and raw XML/JSON are included here.
- Corpus data: PostgreSQL REPEATABLE READ READ ONLY and Neo4j READ_ACCESS; zero database writes.
- Provider requests: 0. API cost: $0.
- Full benchmark, RAGAS, retraining, crawler, ETL and clustering fit/search: not run.
- No credentials were read into artifacts or logs. Key previously exposed in chat must be rotated through Groq’s console.

## Remaining checkpoint

Human review of all six ground-truth drafts is still required. The account’s Free Plan and account-specific limits, zero-cost state, and explicit pilot approval are unknown. The runner remains locked. Corpus checksums are not a recoverable snapshot and PostgreSQL/Neo4j are not globally atomic together.

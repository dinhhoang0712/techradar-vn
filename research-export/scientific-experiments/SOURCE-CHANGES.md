# Source changes

**Date:** 2026-12-03  
**Evidence baseline:** `494b4167848240d00e422ed24d8b163b50a2a9d5`

## Shared LLM configuration

The application LLM consumers in AI RAG Core, ML Clustering labeling, and Data Platform Tech Dedup now read the same root `.env` contract:

- `LLM_PROVIDER`
- `LLM_MODEL`
- `LLM_API_KEY`
- `LLM_MAX_OUTPUT_TOKENS`

Docker Compose passes those settings to the three services. Local settings loaders resolve the repository-root `.env`; provider-specific legacy key variables were removed from the active shared path. Fallback model values were aligned with the configured `gpt-6.2-sol`.

RAG generation, clustering labels, and Tech Dedup use the shared token cap. RAG's direct OpenAI request path and the bounded EXP-03 runner also use the shared key/model settings. Existing test fixtures and configuration documentation were updated.

## Other research changes

- `services/ml-clustering/src/features/graph_features.py`: explicit zero vectors are emitted for isolated technology nodes.
- `services/ml-clustering/tests/test_model_lifecycle.py`: successful mocked LLM response contains the current required coherence fields.
- `apps/web/src/components/admin/LiveMetricsPanel.test.tsx`: unread-count API is mocked and assertions match rendered placeholders.
- Research-only EXP-03 pilot runner caps pilot output at 256 tokens, records branch execution and usage, and separates the new provider run from the archived Groq attempt.

## Verification and side effects

- Docker images for `ai-rag-core`, `ml-clustering`, and `data-platform` built successfully.
- Only the RAG service was recreated; `/health` returned `status=ok`, `neo4j=true`, and container health `healthy`.
- Runtime configuration was checked with the key value redacted.
- No new test suites were run as part of this refresh.
- No API request, production data write, scheduler run, crawler run, ingestion, retraining, model publication, or ETL run occurred.
- All changes remain local; no commit or push was made.


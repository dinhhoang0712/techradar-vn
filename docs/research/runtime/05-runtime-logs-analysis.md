# 05 — Runtime log analysis

**Audit date:** 2026-12-03. Historical log events are separated from the latest runtime.

| Component | Event | Time/evidence | Severity | Impact |
|---|---|---|---|---|
| RAG | Models loaded; `All models ready` | 2026-12-03 UTC startup logs | Informational | Embedding, reranker, and NER initialization succeeded |
| RAG | Pydantic warning for `model_warmup` protected namespace | 2026-12-03 startup | Low | Non-fatal warning; model warmup still completed |
| RAG/Groq | One prior `/internal/ai/llm-summary` request and provider call returned 200 | 2026-12-03 UTC log | Informational | Confirms one LLM call, not full RAG quality/reliability |
| RAG | `/metrics` health probe succeeded before model warmup completion | 2026-12-03 UTC startup logs | Medium | Docker may report healthy while models are still loading |
| PostgreSQL | Repeated `activity_log` writes violated `chk_activity_type` | 2026-11-29 03:20–03:22 UTC | High, historical | Some activity/AI request log writes were rejected; no recurrence seen after 2026-12-03 startup in inspected logs |
| PostgreSQL | Unexpected EOF with an open transaction, followed by fast shutdown | 2026-11-29 03:41 UTC | Medium, historical | Abrupt client disconnect during prior shutdown; current server started successfully |
| Neo4j | GDS metrics disabled warning | 2026-12-03 UTC startup | Low | GDS metrics unavailable; database still started |
| Neo4j | Java Vector API module not readable | 2026-12-03 UTC startup | Low | Potential vector performance optimization unavailable; database and index queries worked |
| Redis | No config file; default config selected | 2026-12-03 UTC startup | Informational | Redis started and answered `PONG` |
| ML clustering | Snapshot artifact download failed; empty store initialized | 2026-12-03 UTC startup | High, current | API responds 503 with zero technologies/clusters |
| ML clustering | Health endpoint repeatedly returned 503 | 2026-11-29 and 2026-12-03 UTC | High, current | Cluster lookup/report enrichment unavailable |
| Data platform | Historical connection-refused to Neo4j and Kafka retry messages | 2026-10-06 UTC | Medium, historical | Startup/dependency ordering failed in that run; services are currently stopped |
| Crawler / Qdrant writer | Kafka connection refused / `NoBrokersAvailable` | 2026-07-25 UTC | High, historical | Vector/ingestion workers could not operate when broker was unavailable |

## Interpretation

- PostgreSQL constraint errors are historical in the inspected log window, but source/research notes indicate a potential event-type mismatch that should be verified against current schema and repository code before remediation.
- Clustering's latest 503 is current and has a direct artifact-load failure in its startup log. MinIO liveness succeeds, but the expected snapshot object is absent at the configured prefix.
- Kafka and Qdrant were brought up for this audit; their consumer/producer applications remain stopped. Their historic logs therefore do not establish current processing failures.
- Neo4j vector API warnings did not prevent a read-only vector-index query from returning results.

## Evidence

- `docker logs --tail ...` and startup-window logs for active/stopped containers (secret-bearing lines suppressed)
- PostgreSQL logs filtered for constraint, EOF, startup, and readiness events
- `docker inspect` health history for clustering
- MinIO snapshot object metadata check (names/count only; no object contents)


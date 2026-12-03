# Runtime research progress

> Cập nhật sau lượt build/khởi động ngày 2026-12-03: xem [13-rebuild-runtime-addendum.md](../13-rebuild-runtime-addendum.md) và [00-final-research-report.md](../00-final-research-report.md). Các trạng thái lịch sử bên dưới được giữ nguyên để phân biệt lần audit ban đầu với lần runtime mới.

**Audit date:** 2026-12-03 (Asia/Saigon). Runtime log timestamps are UTC.  
**Workspace:** `D:\Dev\project\tech-radar`

## Phase status

| Phase | Status | Main result |
|---|---|---|
| 1. Docker discovery | Complete | 24 containers, 26 images, 5 networks, 27 volumes; see `01-docker-inventory.md` |
| 2. Service health | Complete | Core RAG/Neo4j/Postgres/Redis healthy; HTTP and service probes distinguished |
| 3. Database runtime | Complete | PostgreSQL/Neo4j/Redis inspected; Qdrant/Kafka inspected after user-authorized starts |
| 4. AI/RAG runtime | Complete | Models loaded; Neo4j vector query and application SQL connectivity verified; no new inference request |
| 5. Logs | Complete | Historical PostgreSQL constraint failures; current clustering artifact failure |
| 6. Source/runtime comparison | Complete | RAG uses Neo4j, Qdrant branch is separate; gateway, web, and ingest workers stopped |
| 7. Research opportunities | Complete | Prioritized studies with datasets, metrics, permissions, and write/inference risks |
| 8. Documentation | Complete | This directory contains the requested seven reports and this progress file |

## Runtime state changes authorized by the user

During the audit the user authorized starting existing services when needed for evaluation. The following containers were started and remain running:

- `techradar-minio` — healthy
- `techradar-kafka` — broker responds to metadata queries
- `techradar-qdrant` — REST health/collection queries respond
- `techradar-clustering` — running but unhealthy because its configured snapshot artifact is unavailable

No producer/consumer workers, backend, web, crawler, data-platform, embedding-service, or Qdrant writer were started. No application database rows, graph nodes, Qdrant points, or application Kafka messages were intentionally written by this audit. Kafka may maintain its own internal broker metadata during startup. The only intentional operational change was starting the four existing containers as authorized.

## Key findings

1. RAG is operational with loaded E5, ONNX reranker, Vietnamese Electra NER, Groq configuration, Neo4j graph/vector access, and PostgreSQL SQL access.
2. Neo4j holds 4,314 Article embeddings at 768 dimensions and an online vector index; a direct read-only index query returned results.
3. Qdrant has 240 Article points and no Job points; its writer and embedding consumer are stopped. Active RAG retrieval uses Neo4j.
4. Clustering has no serving data because the expected tagged MinIO artifact is unavailable; `/health` returns 503.
5. Kafka contains historical topic offsets but no active consumer groups.
6. PostgreSQL logs contain historical repeated violations of `chk_activity_type` for writes to `activity_log`; no recurrence appeared in the inspected current-startup log window.
7. `tech_analytics` has an unusual recent-month pattern: 2026-08 through 2026-12 have zero job totals while article totals remain nonzero.

## Boundaries and next permissions

- No inference POST, full RAG benchmark, or load test was run.
- Full RAG evaluation invokes the LLM and writes metrics/artifacts to MLflow; request approval for a controlled run, plus confirmation of acceptable API usage/cost and the reviewed query set.
- Restoring/retraining clustering or populating Qdrant would write artifacts/vector data; plan and approve those actions separately.
- Read-only SQL/Cypher profiles can continue without changing application data.

## Evidence handling

Credentials, tokens, connection strings containing credentials, user messages, and sensitive row contents are intentionally excluded. Evidence is summarized from Docker CLI output, HTTP GET results, PostgreSQL catalog/aggregate queries, Neo4j aggregate Cypher, Kafka metadata commands, source paths, and filtered logs.

## Rebuild addendum — 2026-12-03

- Built all eight local application images; pulled and started the vector and observability profiles.
- Started 18 containers; crawler remains stopped because the `crawl` profile was not enabled.
- Web, Spring API, RAG, clustering, Qdrant, Prometheus, Grafana and Loki returned successful HTTP GET checks. PostgreSQL, Neo4j, Redis and MinIO Docker healthchecks were healthy.
- Clustering serves MinIO snapshot `2026-07-25-0841` with 170 labeled technologies, 131 clustered, 39 noise and 26 clusters.
- `RUN_JOBS_ON_START=true` triggered sync/ETL/enrichment, embedding and clustering retraining. Sync/ETL completed; Groq tech dedup returned JSON validation error; clustering training failed at stage 03 with `ImportError` for `FallbackAsyncAdaptedQueuePool` under SQLAlchemy 2.1.9.
- Startup jobs performed data writes; the active Kafka groups and measured job outcomes are recorded in `../13-rebuild-runtime-addendum.md`.
- No tests, RAG benchmark, chat inference or crawler run was performed.
- Integrated technical findings and research plan are in `../00-final-research-report.md`.


# Preflight report

**Observed:** 2026-12-03, Asia/Saigon  
**Repository:** `D:\Dev\project\tech-radar`  
**Commit:** `494b4167848240d00e422ed24d8b163b50a2a9d5` (`master`)  
**Preflight start:** working tree clean; no source changes existed before this experiment folder was created.

## Host and capacity

| Item | Observed |
|---|---|
| OS | Windows 11 Home Single Language, build 26300 |
| CPU | Intel Core i5-12500H, 12 cores / 16 logical processors |
| RAM | 15.71 GiB total; 0.94 GiB free at the later capacity check |
| GPU | NVIDIA GeForce RTX 3050 Laptop GPU, 4 GiB VRAM |
| GPU available to Compose | No GPU reservation/configuration was found for the RAG service; its configured execution is CPU based |
| Disk D: | 45.6 GiB free at preflight |
| Python on host | 3.12.10 |
| Java on host | 21.0.1 |
| Node / npm | 20.20.1 / 10.8.2 |
| Docker Engine | 29.2.1 |
| Maven / Ruff | Not available on host |
| DVC CLI | Not available on host |

Docker images for Data Platform, ML Clustering, RAG, Backend and Web already exist locally. The RAG image is about 6.14 GB and Compose gives that service a 4 GiB memory ceiling. At the time of preflight, free host memory remained below 1 GiB while Neo4j, clustering, PostgreSQL, MinIO and Qdrant were already consuming memory. Therefore the RAG service/model was not started.

## Runtime and data access

- Running before this research: `ml-clustering`, `minio`, `neo4j`, `postgres`, `qdrant`.
- Stopped before this research: `ai-rag-core`, `data-platform`, crawler, Spring API, web, Kafka, Redis, embedding service, Qdrant writer and observability services.
- Clustering `GET /health` returned `status=ok`, `data_available=true`, snapshot `2026-12-03-1135`, 167 membership rows, 117 assigned technologies, 50 noise points and 12 membership clusters.
- Neo4j read queries succeeded; the existing KG health audit was run with sessions forced to `READ_ACCESS`.
- PostgreSQL aggregate queries succeeded inside an explicit `BEGIN READ ONLY` transaction.
- The active chat retrieval implementation uses Neo4j vector/graph retrieval. Qdrant is a separate optional pipeline and currently has 240 article points and 0 job points according to the evidence audit.
- Historical RAG and clustering MLflow SQLite evidence is available from the preceding audit. The December clustering snapshot lacks a matching local DVC lock/cache and lacks `best_metrics.json` and `feature_meta.json`.
- Provider credentials and quota were not inspected or tested. No LLM inference request was sent.

## Side-effect controls

- No crawler, Data Platform process, scheduler, ETL, migration, embedding writer, retraining pipeline, DVC reproduction, model registration, snapshot publish or production write was started.
- Data Platform and Clustering tests ran in ephemeral containers with `--network none`, a read-only root filesystem, bounded memory and only a JUnit output mount.
- Web tests used local Vitest mocks. No browser/API service was started.
- The KG audit issued read-only Cypher queries. PostgreSQL queries used read-only transactions.
- No secrets, account records, article bodies or job descriptions are included in the research export.

## Initial blockers and gates

1. RAG tests cannot run in the deployed RAG image because `pytest` is not installed there; the host environment also lacks the service's ML dependencies. The RAG suite includes a test that runs the actual embedding model, so it must not be attempted within the present memory headroom.
2. The Backend suite requires Maven and isolated PostgreSQL/Neo4j/Redis test services. Maven is absent; existing production-facing data services are not used as test fixtures.
3. Ruff is not installed. The Web unit suite is runnable and was executed.
4. No paid LLM call was made. A RAG pilot would require starting the large RAG service and invoking the configured provider; runtime capacity/provider quota must be confirmed before that pilot.
5. Current graph/analytics values are valid descriptions of stored runtime records, but row-level provenance for later monthly analytics is unresolved. Those values must not be presented as market measurements.
6. A production clustering run would change tracking/model artifacts and may write back to the graph. A research-only tracking/output configuration and a frozen non-production dataset are prerequisites for a clustering experiment.

## Decision

Completed safe preflight and read-only work. Proceeded with isolated unit suites, current runtime smoke evidence, KG health/provenance checks and a draft benchmark. Stopped before RAG inference, RAGAS evaluation, full benchmark, clustering fit/grid search or any approval-gated work.

## Later runtime refresh

The initial observations above describe the preflight state and are intentionally retained. On 2026-12-03, images for `ai-rag-core`, `ml-clustering`, and `data-platform` were built after centralizing the shared root `.env` LLM settings. Only `ai-rag-core` was recreated; its `/health` response was `status=ok`, `neo4j=true`, and container health `healthy`. Provider configuration loaded, but no API request was sent. Free RAM after startup was approximately 0.89 GiB. See `RUNTIME-UPDATE-2026-12-03.md` for current state and evidence classification.

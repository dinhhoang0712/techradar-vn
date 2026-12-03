# 06 — Source code versus runtime

**Audit date:** 2026-12-03.

| Component | Source / Compose declaration | Runtime evidence | Conclusion |
|---|---|---|---|
| RAG API | FastAPI routes in `services/ai-rag-core/app`; Compose maps port 8000 | Healthy, GET health/metrics 200, model warmup complete | Process and models operational; end-to-end RAG answer quality remains unverified |
| Neo4j retrieval | `retriever.py` uses `db.index.vector.queryNodes`; graph retriever uses graph queries | Online 768-dim Article index; graph populated; read-only vector query returned results | Current RAG vector/graph backend is Neo4j |
| PostgreSQL analytics | `retriever_sql.py` reads `tech_analytics`; SQLAlchemy client points to Compose Postgres | RAG-container `SELECT 1` succeeded; table has 1,662 rows | Analytics path has reachable database/data; data freshness and correctness need evaluation |
| ML clustering | `store.py` loads tagged parquet/JSON artifacts from MinIO; FastAPI health checks `data_available` | Container running but unhealthy/503; expected snapshot artifact unavailable; store has 0 rows/clusters | Configured artifact source and runtime contents do not agree; report enrichment cannot currently obtain labels |
| Report enrichment | `report_service.py` calls clustering and catches failures | Clustering returns 503 | Reports may omit cluster labels rather than fail outright |
| Kafka ingestion | Compose declares broker and topics; backend/crawler/data-platform/embedding services consume or produce | Broker answers CLI; groups have no active members; pipeline workers stopped | Historical offsets exist, but no current ingestion/embedding processing |
| Qdrant vector pipeline | Optional `vector` profile: Kafka → embedding-service → qdrant-writer → Qdrant | Qdrant has 240 article points/0 job points; workers stopped; RAG does not call Qdrant | Secondary vector store is populated only partially and disconnected from active RAG retrieval |
| MinIO | Compose object store; clustering expects tagged artifacts | MinIO health is good; requested clustering snapshot object not found | Service health is distinct from artifact completeness |
| Spring API | Backend source proxies product APIs to RAG and clustering | `techradar-spring-api` exited; no host port listening | Product gateway is unavailable |
| Web frontend | `apps/web` and `techradar-web` Compose service | Container exited; no host port listening | Browser product UI is unavailable |
| Redis | Compose service for cache/event features | Healthy, `DBSIZE=0` | Service responds but has no current cache state |

Compose maps several service ports to `0.0.0.0`; this indicates host-wide interface binding, not proven Internet reachability. Compose also contains inline credential defaults. Values are intentionally omitted; review secret management and host binding before any shared/production deployment.

## Evidence paths

- `docker-compose.yml`
- `services/ai-rag-core/app/core/retriever.py`
- `services/ai-rag-core/app/core/retriever_graph.py`
- `services/ai-rag-core/app/core/retriever_sql.py`
- `services/ai-rag-core/app/services/report_service.py`
- `services/ml-clustering/app/store.py`
- `services/ml-clustering/app/main.py`
- `services/embedding-service/embedding_service.py`
- `services/qdrant-writer/qdrant_writer.py`
- `data-platform/main.py`, `data-platform/scheduler/`
- `apps/backend/src/main/resources/application.yml`
- `apps/web/`


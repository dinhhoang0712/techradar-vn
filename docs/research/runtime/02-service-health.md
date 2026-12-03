# 02 — Service health

**Audit date:** 2026-12-03. Application and Docker log timestamps below are UTC.

## Runtime checks

| Service | Container | Health check / endpoint | Result | What this establishes |
|---|---|---|---|---|
| RAG | `techradar-rag` | Docker `GET /metrics`; application `GET /health` | Both HTTP 200; health body reported `status=ok`, `neo4j=true` | FastAPI responds and its Neo4j ping succeeds; not proof of answer quality |
| PostgreSQL | `techradar-postgres` | Compose `pg_isready` | Successful; accepting connections on 5432 | Server accepts connections |
| Neo4j | `techradar-neo4j` | Compose Cypher `RETURN 1`; HTTP `GET /` | Probe succeeded; HTTP 200 on 7474 | Bolt query and HTTP listener respond |
| Redis | `techradar-redis` | Compose `redis-cli ping` | `PONG` | Redis process responds |
| MinIO | `techradar-minio` | Compose liveness GET; host GET `/minio/health/live` | Healthy; HTTP 200 | MinIO process is live; does not prove expected bucket objects exist |
| Kafka | `techradar-kafka` | No Docker healthcheck; Kafka CLI metadata calls | Topic and consumer-group CLI queries succeeded | Broker serves metadata requests |
| Qdrant | `techradar-qdrant` | No Docker healthcheck; GET `/healthz`, `/collections` | HTTP 200; collections returned | REST service responds and reports collection metadata |
| ML clustering | `techradar-clustering` | Compose GET `/health` | HTTP 503, `data_available=false`, zero technologies/clusters | Process responds, but its serving store is empty and unusable |

Four services (MinIO, Kafka, Qdrant, clustering) were started from existing containers after the user authorized this to obtain runtime results. Kafka consumers, crawler, embedding service, Qdrant writer, and data-platform remained stopped.

## Startup and readiness

RAG uses background model warmup. Its `/metrics` healthcheck returned 200 before the startup log recorded `All models ready`. The application `/health` handler only pings Neo4j, not model readiness. Consequently, Docker `healthy` can precede model readiness during startup.

ML clustering has the opposite case: the process starts and answers HTTP but `/health` returns 503 because required snapshot data did not load. This is a useful readiness check and correctly exposes missing serving data.

## API reachability

`GET /openapi.json` on RAG returned the route inventory. Safe GETs observed:

- `/health`
- `/metrics`
- `/embed/status`
- `/chat/session/{session_id}/messages` (listed but not called because it can expose user conversation data)

All routes are declared by the FastAPI app; no POST inference endpoint was called during this audit.

## Evidence

- Compose healthcheck definitions in `docker-compose.yml`
- `services/ai-rag-core/app/api/routes_health.py`
- `services/ai-rag-core/app/main.py`
- `services/ml-clustering/app/main.py`
- `curl GET` to RAG, Neo4j, MinIO, Qdrant, and clustering health paths
- `docker inspect` health state and probe history


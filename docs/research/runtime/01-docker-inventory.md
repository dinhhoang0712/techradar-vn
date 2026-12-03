# 01 — Docker inventory

**Audit date:** 2026-12-03 (Asia/Saigon). Docker log timestamps are UTC.  
**Scope:** Existing `techradar-vn` Docker environment. Inventory was read-only; later in this audit the user authorized starting existing MinIO, Kafka, Qdrant, and ML clustering containers to inspect their runtime data.

## Current container inventory

At the final inventory snapshot Docker had **24 containers**: **8 running** and **16 stopped**. The audit began with four running TechRadar services; four existing services were started during the audit. Stopped containers can retain an `unhealthy` health value from their last probe; that value does not establish that a stopped process is currently unhealthy.

| Container | Image | State | Health | Ports | Role |
|---|---|---|---|---|---|
| `techradar-rag` | `techradar/ai-rag-core:latest` | Running | Healthy | `8000:8000` | FastAPI AI/RAG |
| `techradar-clustering` | `techradar/ml-clustering:latest` | Running | Unhealthy | `8001:8001` | Cluster artifact serving |
| `techradar-neo4j` | `neo4j:5` | Running | Healthy | `7474`, `7687` | Knowledge graph and RAG vector index |
| `techradar-postgres` | `postgres:16-alpine` | Running | Healthy | `5432` | Application and analytics database |
| `techradar-redis` | `redis:7-alpine` | Running | Healthy | `6379` | Cache and event support |
| `techradar-minio` | `minio/minio:RELEASE.2025-09-07T16-13-09Z` | Running | Healthy | `9000`, `9001` | Object storage for data/ML artifacts |
| `techradar-kafka` | `apache/kafka:3.7.0` | Running | No healthcheck | `9092` | Broker; no consumer containers active |
| `techradar-qdrant` | `qdrant/qdrant:v1.18.2` | Running | No healthcheck | `6333`, `6334` | Optional vector store |
| `techradar-data-platform` | `techradar/data-platform:latest` | Exited (137) | Unavailable | — | Bronze/Silver/Gold pipeline |
| `techradar-web` | `techradar/web:latest` | Exited (0) | Unavailable | — | TechRadar web frontend |
| `techradar-spring-api` | `techradar/backend:latest` | Exited (137) | Unhealthy (stale) | — | Spring API gateway/backend |
| `techradar-crawler` | `techradar/crawler:latest` | Exited (137) | Unavailable | — | Crawling and Kafka production |
| `techradar-embedding-service` | `techradar-vn-embedding-service` | Exited (137) | Unavailable | — | Kafka vector consumer |
| `techradar-qdrant-writer` | `techradar-vn-qdrant-writer` | Exited (1) | Unavailable | — | Kafka-to-Qdrant writer |
| `techradar-mailhog` | `8d76a3d4ffa3` | Exited (2) | Unavailable | — | Development SMTP |
| `ticketing-platform` | `0e112e719371` | Exited (137) | Unhealthy (stale) | — | Other stack; not mapped to TechRadar |
| `frontend` | `a0322f368d2b` | Exited (0) | Unhealthy (stale) | — | Other stack; not mapped to TechRadar |
| `identity-service` | `de32298c9c41` | Exited (143) | Unhealthy (stale) | — | Other stack; not mapped to TechRadar |
| `kafka-ui` | `provectuslabs/kafka-ui:v0.7.2` | Exited (137) | Unhealthy (stale) | — | Other stack |
| `postgres` | `postgres:16-alpine` | Exited (0) | Unhealthy (stale) | — | Other stack |
| `broker` | `confluentinc/cp-kafka:7.5.0` | Exited (143) | Unhealthy (stale) | — | Other stack |
| `postgres-identity-service` | `postgres:16-alpine` | Exited (0) | Unhealthy (stale) | — | Other stack |
| `postgres-ticketing-platform` | `postgres:16-alpine` | Exited (0) | Unhealthy (stale) | — | Other stack |
| `zookeeper` | `confluentinc/cp-zookeeper:7.5.0` | Exited (143) | Unhealthy (stale) | — | Other stack |

## Resource sample

One `docker stats --no-stream` snapshot; it is not a performance baseline.

| Container | CPU | Memory / limit | Network I/O | Block I/O |
|---|---:|---:|---:|---:|
| RAG | 0.20% | 1.631 GiB / 4 GiB | 223 kB / 68.9 kB | 2.02 MB / 426 kB |
| Clustering | 7.03% | 137.8 MiB / 2 GiB | 5.52 kB / 6.09 kB | 116 MB / 455 kB |
| Neo4j | 72.73% | 1.585 GiB / 7.612 GiB | 86.8 MB / 3.63 MB | 253 MB / 179 MB |
| PostgreSQL | 2.40% | 46.79 MiB / 7.612 GiB | 7.16 kB / 3.82 kB | 44.5 MB / 500 kB |
| MinIO | 0.00% | 91.67 MiB / 7.612 GiB | 13 kB / 7.85 kB | 126 MB / 741 kB |
| Redis | 2.26% | 6.801 MiB / 7.612 GiB | 3.33 kB / 126 B | 10.9 MB / 0 B |
| Kafka | 1.39% | 420.8 MiB / 7.612 GiB | 1.38 kB / 126 B | 132 MB / 7.29 MB |
| Qdrant | 0.24% | 80.97 MiB / 7.612 GiB | 9.71 kB / 8.48 kB | 47.8 MB / 102 kB |

Neo4j CPU was elevated in this single sample while graph/index inspection was in progress. More measurements are needed before inferring sustained load.

## Images, networks, and volumes

Docker reported **26 images**, **5 networks**, and **27 volumes** at the final snapshot.

Images:

`race-condition-attack:latest`, `ticketing-platform:local`, `identity-service:local`, `reliable-event-ticketing-frontend:local`, `test-backend:latest`, `test-frontend:latest`, `redis:7`, `techradar/data-platform:latest`, `techradar/crawler:latest`, `techradar-vn-embedding-service:latest`, `techradar-vn-qdrant-writer:latest`, `techradar/ml-clustering:latest`, `techradar/backend:latest`, `techradar/ai-rag-core:latest`, `techradar/web:latest`, `ml-clustering-test:latest`, `neo4j:5`, `postgres:16-alpine`, `qdrant/qdrant:v1.18.2`, `redis:7-alpine`, `minio/minio:RELEASE.2025-09-07T16-13-09Z`, `provectuslabs/kafka-ui:v0.7.2`, `apache/kafka:3.7.0`, `confluentinc/cp-kafka:7.5.0`, `confluentinc/cp-zookeeper:7.5.0`, and `mailhog/mailhog` (digest-pinned in Compose).

Networks: Docker built-ins `bridge`, `host`, `none`, plus `reliable-event-ticketing_default` and `techradar-vn_default`. The running TechRadar containers were attached to `techradar-vn_default`, a bridge network with Docker service-name discovery.

Named TechRadar volumes and mount points:

| Volume | Container/path |
|---|---|
| `techradar-vn_postgres_data` | PostgreSQL `/var/lib/postgresql/data` |
| `techradar-vn_neo4j_data` | Neo4j `/data` |
| `techradar-vn_neo4j_logs` | Neo4j `/logs` |
| `techradar-vn_redis_data` | Redis `/data` |
| `techradar-vn_qdrant_data` | Qdrant `/qdrant/storage` |
| `techradar-vn_minio_data` | MinIO `/data` |
| `techradar-vn_ml_clustering_cache` | Clustering `/tmp/ml-clustering-cache` |
| `techradar-vn_embedding_hf_cache` | Embedding service `/app/.cache` |
| `techradar-vn_crawler_data` | Crawler `/app/data` |

Kafka also has three anonymous volumes. Additional volumes belong to the other Docker stack and test environment. Only metadata was inspected; no volume content was changed.

## Evidence

- `docker ps -a --format ...`, `docker compose ps -a`
- `docker stats --no-stream`
- `docker images --format ...`, `docker network ls`, `docker volume ls`
- `docker network inspect techradar-vn_default` (container names and IPs only)
- `docker inspect` (state, health, mounts; environment values excluded)


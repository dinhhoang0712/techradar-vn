# 13 — Runtime addendum: build and restart

**Inspection date:** 2026-12-03 (Asia/Ho_Chi_Minh)  
**Workspace:** `D:\Dev\project\tech-radar`  
**Purpose:** Record the runtime state after rebuilding images and restarting the Compose application. This document supplements historical runtime reports; it does not overwrite their original observations.

## Build and startup actions

Commands run:

```text
docker compose --profile crawl --profile vector build
docker compose up -d
docker compose --profile vector --profile observability up -d
```

The first command built the eight application images: web, Spring API, crawler, embedding-service, qdrant-writer, ai-rag-core, ml-clustering and data-platform. The latter command pulled and started the profile-based monitoring images. No test suite was run; the Spring Dockerfile builds with `mvn clean package -DskipTests`.

The default stack and `vector` and `observability` profiles were started. The `crawl` profile was not enabled; crawler remained stopped. No `down`, volume removal, database reset or explicit migration command was run.

## Container and HTTP status at verification

| Component | Container/process | Result | Evidence |
|---|---|---|---|
| Web | `techradar-web` | HTTP 200; container running | `GET http://localhost:5173/` |
| Spring API | `techradar-spring-api` | HTTP 200, `status=UP`; healthcheck healthy | `GET http://localhost:8080/api/v1/health` |
| RAG | `techradar-rag` | HTTP 200, `status=ok`, Neo4j true; healthcheck healthy | `GET http://localhost:8000/health` |
| ML clustering | `techradar-clustering` | HTTP 200, `status=ok`, data available; healthcheck healthy | `GET http://localhost:8001/health` |
| PostgreSQL | `techradar-postgres` | Docker healthcheck healthy | `docker compose ps --all` |
| Neo4j | `techradar-neo4j` | Docker healthcheck healthy | `docker compose ps --all` |
| Redis | `techradar-redis` | Docker healthcheck healthy | `docker compose ps --all` |
| MinIO | `techradar-minio` | Docker healthcheck healthy | `docker compose ps --all` |
| Qdrant | `techradar-qdrant` | HTTP 200, version 1.18.2; container running | `GET http://localhost:6333/` |
| Prometheus | `techradar-prometheus` | HTTP 200, server healthy | `GET http://localhost:9090/-/healthy` |
| Grafana | `techradar-grafana` | HTTP 200, database OK | `GET http://localhost:3001/api/health` |
| Loki | `techradar-loki` | `GET /ready` returned HTTP 200 after startup | `GET http://localhost:3100/ready` |
| Crawler | `techradar-crawler` | Stopped, exit 137 from prior run | `docker compose ps --all`; crawl profile not enabled |

There were 18 running containers and one stopped crawler container at the last inventory. Some worker, broker and monitoring containers do not define Docker healthchecks; “running” is not the same as application-level readiness.

## Clustering serving snapshot

`GET /health` returned:

```json
{
  "status": "ok",
  "data_available": true,
  "snapshot_tag": "2026-07-25-0841",
  "requested_snapshot_tag": "2026-07-25-0841",
  "artifact_source": "minio",
  "n_techs_total": 170,
  "n_clustered": 131,
  "n_noise": 39,
  "n_clusters": 26
}
```

The current Compose default pins `MLCLUSTER_SNAPSHOT_TAG` to the latest complete artifact set found during inspection, `2026-07-25-0841`. The missing `2026-07-25-1009` tag was not used. Earlier read-only inspection found 407 technology rows in that snapshot's `technologies.parquet`, while the health counts describe the 170 rows in `best_labels.parquet`.

## Startup jobs and data writes

The container environment had `RUN_JOBS_ON_START=true`. Consequently, starting `data-platform` ran its configured initialization jobs immediately. This environment setting had been present before the rebuild; its value was checked without reading or printing credentials.

Observed job results:

| Job | Observed result | Evidence |
|---|---|---|
| Gold PostgreSQL ETL | 392 rows upserted | `techradar-data-platform` log |
| Neo4j job sync | 815 jobs synced | `techradar-data-platform` log |
| Neo4j article sync | 4,233 articles synced | `techradar-data-platform` log |
| Neo4j enricher | 4,094 company-technology relations; 9,799 related-technology relations; 400 mention/trend updates; 395 category updates | `techradar-data-platform` log |
| Embedding trigger | Trigger accepted; RAG logged “no new Article to embed” | `techradar-data-platform` and `techradar-rag` logs |
| Technology deduplication | Failed: Groq HTTP 400 `json_validate_failed` | `techradar-data-platform` log |
| Clustering retrain | Failed at `pipelines.stage_03_train` after 185 seconds | pipeline status and `techradar-clustering` log |

These startup jobs performed application data writes through the configured ETL and graph synchronization. Therefore, this runtime state is not a read-only continuation of the prior audit.

At retrain failure, the runtime image had SQLAlchemy `2.1.9`; the stage traceback ended with:

```text
ImportError: cannot import name 'FallbackAsyncAdaptedQueuePool' from 'sqlalchemy.pool'
```

The failure occurred before labeling and writeback stages. A fresh tag `2026-12-03-1057` was generated in the running clustering container, but the pipeline did not reach its publish stage. The serving API remained on the explicitly configured `2026-07-25-0841` artifact. The dependency compatibility issue remains unresolved.

## Kafka and vector workers

The following active consumer groups were listed from Kafka:

```text
embedding-service-articles
embedding-service-jobs
neo4j-writer-group
silver-processor
bronze-writer
notification-dispatcher
techradar-group
qdrant-writer
```

The vector profile starts embedding and Qdrant writer consumers. Data-platform starts Bronze/Silver consumers. Kafka messages can therefore be processed while these services remain running. The crawler producer remained stopped.

## Observability notes

Loki initially returned HTTP 503 while initializing. Its `/ready` endpoint later returned HTTP 200. Startup logs also showed old container log entries being rejected because their timestamps fell outside Loki's accepted window; this did not prevent Loki from becoming ready.

## Verification boundaries

- Health and HTTP checks were GET-only.
- No chat/RAG inference request or benchmark was run.
- No tests were run.
- No resource load test was run.
- Crawler was not started.
- Startup jobs did perform sync/ETL writes, as documented above.
- No credential values or personal row content are included.

## Evidence commands

```text
docker compose --profile crawl --profile vector build
docker compose up -d
docker compose --profile vector --profile observability up -d
docker compose --profile crawl --profile vector --profile observability ps --all
GET /, /api/v1/health, /health, /pipeline/status, /-healthy, /api/health, /ready
docker logs --since 10m <service-container>
docker exec techradar-kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --list
```

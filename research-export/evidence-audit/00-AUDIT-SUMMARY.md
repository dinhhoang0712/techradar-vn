# TechRadar VN — scientific evidence audit

- Audit performed: `2026-12-03T13:14:13+00:00` (Asia/Saigon date `2026-12-03`).
- Repository commit: `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19`.
- Scope followed: existing artifacts first; source code was not edited; no crawler, benchmark, retraining, DVC reproduction, MLflow champion change, database write, snapshot publish, or data deletion was performed.
- SQLite MLflow stores were opened read-only. Runtime queries used HTTP GET, read-only Cypher, PostgreSQL read-only session, and Qdrant GET.

## Verified from original artifacts

- RAG MLflow SQLite: `10` run records. `RAG status counts: {"FINISHED": 9, "FAILED": 1}; clustering status counts: {"FAILED": 17, "FINISHED": 521}.` Four local metric-proxy variants contain per-query-index scalar scores in SQLite, but query text, ground truth, generated answer, and retrieved context artifacts are absent.
- Clustering MLflow SQLite: `538` run records. Current DB is historical and does not contain the December snapshot run. Model registry has `21` versions and alias records `[{"name": "tech_clusterer", "alias": "champion", "version": 21}]`.
- Existing PhoBERT output JSON contains `284` labeled records and the stored summary reproduced in `15-PHOBERT-EVALUATION-AUDIT.md`; raw titles/content are withheld from export.
- Existing DVC lock and current params disagree on Node2Vec, selection metric and label provider. Exact per-run evidence and artifact availability are in `09-DVC-ARTIFACT-AUDIT.md`.
- TF-IDF KMeans metrics exist in a narrative report but its cited source CSV is absent. Feature-ablation result CSVs were not found.

## Verified at runtime

- MinIO and clustering API are healthy. Current manifest snapshot is `2026-12-03-1135`; API reports `167` membership rows, `117` assigned, `50` noise, and `12` clusters.
- Docker Compose status snapshot: `[{"service": "techradar-clustering", "state": "running", "status": "Up 30 minutes (healthy)"}, {"service": "techradar-crawler", "state": "exited", "status": "Exited (137) 4 months ago"}, {"service": "techradar-data-platform", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-embedding-service", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-grafana", "state": "exited", "status": "Exited (0) 2 hours ago"}, {"service": "techradar-kafka", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-loki", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-mailhog", "state": "exited", "status": "Exited (2) 2 hours ago"}, {"service": "techradar-minio", "state": "running", "status": "Up 30 minutes (healthy)"}, {"service": "techradar-neo4j", "state": "running", "status": "Up 27 minutes (healthy)"}, {"service": "techradar-postgres", "state": "running", "status": "Up 27 minutes (healthy)"}, {"service": "techradar-prometheus", "state": "exited", "status": "Exited (0) 2 hours ago"}, {"service": "techradar-promtail", "state": "exited", "status": "Exited (0) 2 hours ago"}, {"service": "techradar-qdrant", "state": "running", "status": "Up 27 minutes"}, {"service": "techradar-qdrant-writer", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-rag", "state": "exited", "status": "Exited (0) 2 hours ago"}, {"service": "techradar-redis", "state": "exited", "status": "Exited (0) 2 hours ago"}, {"service": "techradar-spring-api", "state": "exited", "status": "Exited (137) 2 hours ago"}, {"service": "techradar-web", "state": "exited", "status": "Exited (0) 2 hours ago"}]`.
- The 12 labels split into `9` LLM-marked coherent and `3` mixed/noise. This describes model output, not expert validation.
- Neo4j, PostgreSQL and Qdrant were started only for aggregate read-only inspection. Neo4j/Qdrant/PostgreSQL details are in `16-RUNTIME-DATABASE-EVIDENCE.md`.
- PostgreSQL `tech_analytics` has zero aggregate job counts in August–November 2026 and a non-zero December aggregate. Dev seed migrations through July cover earlier history; provenance for these later months is UNKNOWN, so no market conclusion follows.
- GitHub Actions for this exact commit reports `1` success and `4` failures across `5` workflows; details and missing log limits are in `17-TESTING-AND-CI-EVIDENCE.md`.
- RAG, Spring API, Data Platform, crawler and other job-running services remained stopped; therefore their current health/model state is `NOT_AVAILABLE`.

## Limitations and next experiments

The strongest research gaps are retrieval/generation artifacts with question-level evidence, paired controlled ablation with reviewed ground truth, reproducible feature ablation and baseline CSVs, expert validation of cluster coherence, complete DVC provenance for the December snapshot, and a declared PhoBERT data split/model artifact. See `20-MISSING-EVIDENCE-AND-CONTRADICTIONS.md`.

## Export index

`01`–`20` contain the CSV/JSON/Markdown outputs. Original config and artifact copies, where available, are under `source-artifacts/`. Missing outputs are explicitly marked `NOT_FOUND`/`UNKNOWN`; documentation-only values are labeled as such.

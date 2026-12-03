# 14 — Runtime fixes and retraining result

**Date:** 2026-12-03 (Asia/Ho_Chi_Minh)  
**Purpose:** Record the fixes and follow-up runtime checks after the failures documented in [13-rebuild-runtime-addendum.md](13-rebuild-runtime-addendum.md). This addendum supersedes its clustering and tech-dedup status; the earlier observations remain part of the audit history.

## Fixes

The clustering image now constrains SQLAlchemy to `>=2.0,<2.1` in both full and API requirements. MLflow 2.16.2 imports `FallbackAsyncAdaptedQueuePool` from `sqlalchemy.pool`; the symbol is absent from the previously installed SQLAlchemy 2.1.9. The rebuilt image resolved SQLAlchemy 2.0.58, and importing the MLflow pool class succeeded.

Tech dedup now submits unresolved technology names to Groq in batches of 10, waits 7 seconds between batches, and retries rate-limit responses with bounded backoff using the provider's retry headers when present. The first end-to-end attempt with batches of 20 exposed Groq's 8,000-token-per-minute limit after batch 6; it stopped before applying LLM-produced decisions. The retry with smaller batches completed all 28 batches. A separate four-name Groq call also returned JSON that both application parsers accepted.

Clustering retrain now writes `latest.json` to MinIO after all snapshot artifacts have uploaded. Compose defaults `MLCLUSTER_SNAPSHOT_TAG` to `latest`, which resolves this manifest to the completed snapshot and lets serving adopt future successful retrains without editing the tag manually.

## Runtime results

The retrain triggered on 2026-12-03 completed all five DVC stages in 291 seconds under tag `2026-12-03-1135`. The pipeline published:

- `models/2026-12-03-1135/best_labels.parquet`
- `labels/2026-12-03-1135/cluster_labels.json`
- `raw/snapshot_2026-12-03-1135/technologies.parquet`
- `models/2026-12-03-1135/near_clusters.json`

The MinIO latest manifest now resolves to `2026-12-03-1135`. After rebuilding and recreating clustering, `GET /health` returned `status=ok`, `data_available=true`, source `minio`, and the new snapshot: 167 labeled technologies, 117 assigned to 12 clusters, and 50 noise points.

The manually triggered tech-dedup job completed successfully for 272 unresolved names: four high-confidence merges and 268 category assignments; no entries were sent to the review queue. The job also applied existing aliases before its LLM phase. The runtime configuration used Groq model `openai/gpt-oss-120b`; its credential value is not recorded here.

`RUN_JOBS_ON_START` is now `false` in the local `.env` and was also passed to the Compose command that recreated data-platform, so ordinary restarts will not repeat the initial sync/ETL/retrain jobs. Scheduled and manual job triggers remain available. Data-platform and clustering are running; clustering is healthy.

## Verification limits and data effects

The clustering pipeline wrote its local DVC/MLflow artifacts, wrote back its configured clustering relationships, uploaded the four snapshot files, and advanced the MinIO latest manifest. Tech dedup changed Neo4j by merging four high-confidence duplicate nodes and changed PostgreSQL category/alias records. These are intentional effects of rerunning the previously failed jobs.

No test suite was run. Runtime verification consisted of dependency import, one small Groq JSON call, the complete scheduled dedup code path, retrain status and logs, MinIO publication, and the clustering health endpoint. The successful run establishes that these jobs completed with the observed runtime data and configuration; it does not establish general clustering quality or dedup accuracy.

## Follow-up correction — cluster labels

A later UI/API audit found that the retrain's membership artifacts were published, but Stage 04 had not produced usable labels: all 12 entries were `UNLABELED` because clustering still configured the unavailable Groq model `llama-3.3-70b-versatile`. The health response counted membership clusters, not label success, so `n_clusters=12` alone did not establish that the UI could display them. The model was corrected to `openai/gpt-oss-120b`; the existing served snapshot was relabeled without changing assignments. Current serving data has 9 LLM-labeled coherent clusters, 3 Mixed/Noise clusters and no `UNLABELED` labels. See [16-clustering-label-failure-and-fix.md](16-clustering-label-failure-and-fix.md) for evidence and limits.

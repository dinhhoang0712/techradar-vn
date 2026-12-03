# Technical evidence matrix

Observation `2026-12-03T13:14:13+00:00`, commit `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19`.

| Claim/evidence area | Export | Primary source | Observed evidence | Strength/limit |
|---|---|---|---|---|
| RAG runs/params/metrics | 01–04 CSV | SQLite read-only | 10 runs; 89 params; 339 metric rows | HIGH for logged fields; artifact payload missing |
| Clustering runs/params/metrics | 05–07 CSV | SQLite read-only | 538 runs; 2674 params; 3878 metric rows | HIGH for local DB contents; historical through July 2026 |
| Model registry | 08 MD | SQLite model_versions/aliases | 21 versions; aliases [{"name": "tech_clusterer", "alias": "champion", "version": 21}] | HIGH for local registry DB |
| DVC configuration | 09 MD + source-artifacts/dvc | source files and lock | lock May 13 differs from current params | HIGH |
| Feature ablation | 10 MD | script, local MLflow search, results dir | 0 identified MLflow ablation runs | NOT_FOUND if none; script alone is not run evidence |
| TF-IDF baseline | 11 MD | baseline report; results directory absent | documented values only | MEDIUM for document, no raw CSV |
| Current clustering membership | 12 MD, 14 CSV | MinIO Parquet + serving API | 167 membership rows | HIGH |
| Current cluster names | 13 JSON | MinIO-backed API | 9 coherent-marked; 3 mixed/noise | HIGH for automated output; not expert validation |
| PhoBERT | 15 MD | existing merged JSON evaluation_summary | 284 samples | HIGH for stored summary; model/split missing |
| Runtime databases | 16 MD | Neo4j/Postgres/Qdrant read-only | aggregate counts and metadata | HIGH at observation time |
| Testing/CI | 17 MD | local report scan + GitHub Actions REST snapshot | 1 success / 4 failure on audited SHA; 0 local test reports | HIGH for conclusions/failed steps; failed test counts unavailable |

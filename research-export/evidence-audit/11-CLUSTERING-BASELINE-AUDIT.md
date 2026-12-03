# TF-IDF + KMeans baseline audit

- Source narrative: `services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md`.
- Claimed run mode and snapshot in that report: offline/title-only, snapshot `2026-05-13`, N=40 after filtering; raw snapshot described there as 85 technologies, 84 after canonicalization, 40 after noise filtering.
- The report documents these five KMeans trials. Values below are **documentation-only**, not independently re-read from the missing original CSV:

| k | Silhouette | Davies–Bouldin | Calinski–Harabasz | cluster size min/median/max |
|---:|---:|---:|---:|---|
| 20 | 0.1715 | 0.8013 | 3.80 | 1 / 1.5 / 5 |
| 24 | 0.1543 | 0.6636 | 3.86 | 1 / 1.0 / 5 |
| 28 | 0.1423 | 0.5404 | 4.37 | 1 / 1.0 / 4 |
| 32 | 0.1192 | 0.4348 | 5.18 | 1 / 1.0 / 4 |
| 36 | 0.0987 | 0.2527 | 8.32 | 1 / 1.0 / 3 |

- The same report documents an HDBSCAN champion: 4 clusters, noise ratio 0.317, silhouette 0.4035, Davies–Bouldin 0.8114, Calinski–Harabasz 19.56, DBCV 0.2477; RELATED_TO evaluated pairs 0. These values are also documentation-only. The cited original CSV `experiments/results/tfidf_kmeans_baseline_2026-05-13.csv` and the entire `results/` directory are absent.
- Champion metrics, trial values, corpus mode and RELATED_TO counts are not independently reproduced from raw run artifacts. No CSV was synthesized from the report table.
- No later baseline run was found in the local clustering MLflow database by run name or snapshot metadata.
- `services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md` is included as the source narrative; inspect it for limitations before citing its values.

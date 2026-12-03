# Reproducibility manifest

- Audit timestamp (UTC): `2026-12-03T13:14:13+00:00`.
- Repository root: `D:\Dev\project\tech-radar`.
- Git commit: `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19`.
- Host timezone used for user-facing date: `Asia/Saigon` (UTC+07:00).
- SQLite files were opened with `mode=ro`; database SHA-256 values are captured below.
- Runtime snapshot tag: `2026-12-03-1135` from MinIO-backed clustering health.
- Versions: Docker server `29.2.1`; Python `3.12.10`.
- No random seed, training invocation, evaluation invocation, crawler, DVC reproduction, or writeback occurred during evidence collection.

| Source path | Exists | Bytes | mtime UTC | SHA-256 |
|---|---:|---:|---|---|
| `services/ai-rag-core/mlflow.db` | True | 905216 | 2026-07-24T12:23:50+00:00 | `b76660d370508419a2f1aeb296f077edadf3277ff76547308e87e0bd33d777e9` |
| `services/ml-clustering/mlruns.db` | True | 3010560 | 2026-07-18T12:02:21+00:00 | `aee9d920306caa879535cbca8cc78e79e6247b8691fcad708d48883d1d9fb53b` |
| `services/ml-clustering/dvc.yaml` | True | 1802 | 2026-12-03T11:56:41+00:00 | `1f571ff38b36eece6bcc38c5607bc6c5853af60afc77eab1719790b0b06c4559` |
| `services/ml-clustering/dvc.lock` | True | 7424 | 2026-05-26T03:33:45+00:00 | `ac954ab082c5d87977e6f969ebb6f56abe6ae5dfe3ad93d9ad1d5ca3b76cdd90` |
| `services/ml-clustering/params.yaml` | True | 6516 | 2026-12-03T11:56:41+00:00 | `7c53ca5dc2380f77d2faebf08e84f1a9ae97abbaa581de14633f94477764da56` |
| `services/ml-clustering/experiments/run_feature_ablation.py` | True | 8913 | 2026-07-21T12:35:47+00:00 | `c9a3e77f5ad572a76a679165c1573389fe2345ecc410a4f63c246cc685ef3e7e` |
| `services/ml-clustering/experiments/run_tfidf_kmeans_baseline.py` | True | 16728 | 2026-07-23T12:27:31+00:00 | `f26148e56a93c30c3ee5931723ae8b447d14d3dbfdc2f8f30e6bca7c187bef54` |
| `services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md` | True | 12314 | 2026-07-23T12:27:31+00:00 | `df2f6b196e705b0d9143553af2321efb9d5c8cf45af2bd99acee6b929efac1d8` |
| `services/crawler/tools/labeling/output_data/raw_data_merged_label.json` | True | 1412643 | 2026-07-17T12:37:00+00:00 | `b86e71c9a83e8354cf8c516022bc5c6455c08203e6928156b43986a65f8f3e99` |
| `research-export/evidence-audit/source-artifacts/ci/github-actions-current-commit.json` | True | 1803 | 2026-12-03T13:05:02+00:00 | `ea8de666281fd97d3aaa1ce01937c3d8d9394ec3e157d2cc23ca6039ca5fffd5` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/latest.json` | True | 76 | 2026-12-03T13:14:16+00:00 | `44b19f212a3e620788c8e8fa69c175fc2ebedb262f271328b6fdf1d9623b8b0b` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/best_labels.parquet` | True | 5941 | 2026-12-03T13:14:16+00:00 | `6445c97fc6e3c3d6731104e2280fe0c2f055a21dade599fe9abd0b1bc90b9ca5` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/best_labels.csv` | True | 11474 | 2026-12-03T13:14:21+00:00 | `28ea08c52b137b300c5dd31687e919b0507105fe8b5137d4e6a7e91d6d8b82f2` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/technologies.parquet` | True | 12510 | 2026-12-03T13:14:17+00:00 | `e542fd6b0748812a1c2d02ef73d0165e47519193cf271301a5273616517ab064` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/technologies.csv` | True | 27074 | 2026-12-03T13:14:20+00:00 | `fecb2f992fd1d92df9ea8fb275c94026f249280a010f6460f2029b022ec6bd19` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/cluster_labels.json` | True | 9073 | 2026-12-03T13:14:18+00:00 | `d3c5d29f34bdf89ccf2382950e9057aefd134015bf3e1170b1794acae340d974` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/near_clusters.json` | True | 12524 | 2026-12-03T13:14:18+00:00 | `508c2d09e8fb96278717be58b896cd572e724ecb612fa2982530ef2aea131d44` |
| `research-export/evidence-audit/source-artifacts/snapshot-2026-12-03-1135/artifact-status.json` | True | 2985 | 2026-12-03T13:11:31+00:00 | `699724cc3ebd5eee28cce37900360107aedc425a696760fb56c2aefc8667f4ff` |
| `research-export/evidence-audit/13-CLUSTER-LABELS.json` | True | 11139 | 2026-12-03T13:14:14+00:00 | `5e765e073a300df71c4a1561e23d0e5cdd23ad73a412f7fa9800fd0048143978` |
| `research-export/evidence-audit/14-CLUSTER-MEMBERS.csv` | True | 17406 | 2026-12-03T13:14:14+00:00 | `4c2336c4fb770a6838512a9f6eb7725f665fb31669f31643f2ccc5c27767c1b4` |

Generated exports are derived from the listed SQLite records, existing JSON/config files, and runtime read-only responses. No credentials, user records, conversation contents, job descriptions, or article text are included.

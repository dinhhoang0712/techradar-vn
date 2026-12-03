# DVC and artifact audit

- Observation: `2026-12-03T13:14:13+00:00`; repository commit `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19`.
- `dvc.yaml`, `dvc.lock`, current `params.yaml`, and the redacted `.dvc/config` are attached under `source-artifacts/dvc/`.
- Current workspace `params.yaml` snapshot tag is `2026-05-13`.
- DVC lock snapshot tag: `2026-05-13`; lock records Node2Vec disabled, training selection metric `silhouette`, and labeling provider `openai`.
- Current `params.yaml`: Node2Vec enabled, primary selection metric `dbcv`, and labeling provider `groq`.
- MLflow parent run named `train_2026-05-13` has stored parameter rows: `[{"key": "cfg.clustering.selection.primary_metric", "value": "dbcv"}, {"key": "cfg.features.node2vec.enabled", "value": "True"}, {"key": "cfg.labeling.provider", "value": "openai"}, {"key": "cfg.snapshot.tag", "value": "2026-05-13"}]`. These are the direct run-specific configuration evidence; they do not establish configuration for the December snapshot.
- DVC cache directory present: `False`. `.dvc/config` byte length: `0`. No configured DVC remote is recorded in that file.
- DVC CLI available in this host environment: `False`. No DVC command was needed; `dvc repro` was not run.
- Current DVC lock outputs use snapshot `2026-05-13`; only partial local artifacts exist for `2026-05-10`, `2026-05-11`, and published `2026-05-13`. The lock-referenced `data/raw/snapshot_2026-05-13`, `data/features/2026-05-13`, model directory and metric JSON are not present in the workspace.
- December snapshot artifacts are served from MinIO, not backed by a matching local DVC lock/cache in this workspace. `best_metrics.json`, `feature_meta.json`, and `label_metrics.json` for `2026-12-03-1135` are `{"best_metrics": {"exists": false}, "feature_meta": {"exists": false}, "label_metrics": {"exists": false}}`.
- `dvc repro` was not run.

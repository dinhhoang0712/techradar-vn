# Feature ablation audit

- Source implementation: `services/ml-clustering/experiments/run_feature_ablation.py`.
- Results directory `services/ml-clustering/experiments/results/`: **NOT_FOUND**.
- Search of the local clustering MLflow DB found `0` run records whose name/parameters identify them as ablation runs.
- Required variants `baseline_all`, `no_node2vec`, `no_name_embedding`, `no_job_tfidf`, `no_skill_jaccard`, `no_article_temporal`: **NOT_FOUND as result CSV/run evidence**.
- Therefore each requested variant is `UNKNOWN` (the presence of an experiment script alone does not prove it ran). No metrics, run IDs, seeds, or raw snapshot are inferred.
- Note: the script's `no_name_embedding` setting only disables the name-embedding feature; it does not necessarily disable article embedding aggregation. That interpretation follows the current source configuration and must be considered when designing a future ablation.
- No ablation was launched in this audit.

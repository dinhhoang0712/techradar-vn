# EXP-05 clustering experiment design

**Status: DESIGN ONLY. No fitting, tuning, MLflow write, or model publication occurred.**

## Frozen data requirement

The served December snapshot has 167 membership rows (117 assigned, 50 noise, 12 clusters), while its raw technology artifact has 381 rows. A read-only ID reconciliation found that all 167 membership IDs are present in the 381 raw IDs; the remaining 214 raw IDs are absent from membership, and no membership ID is absent from raw. This reconciles the set difference, but not the reason for exclusion: the December artifact has no matching `best_metrics.json`, `feature_meta.json`, or exact training parameters. Do not treat current `params.yaml` as the configuration that produced this snapshot.

Before a clustering comparison, create a research-only frozen export from read-only runtime data with checksums, timestamp, inclusion filters, canonical technology IDs, source query, and provenance. Do not use production snapshot tags for new outputs. The set relationship is known (167 IDs are a subset of 381; 214 have no membership), but the filtering/eligibility cause is unresolved. Recover the exact inclusion rule or establish a newly declared research inclusion rule before fitting; do not silently treat all 381 as eligible or assume the 214 are noise.

## Experiment matrix

1. **Algorithm comparison:** same frozen feature matrix and eligible rows for KMeans, DBSCAN and HDBSCAN. Choose parameter ranges from N, density diagnostics and documented constraints rather than copying the historical K=20–36 grid.
2. **Representation comparison:** TF-IDF, semantic/name representation, graph feature blocks, graph plus semantic, and full fusion. Keep the clustering algorithm and tuning protocol fixed; if not possible, label results end-to-end pipeline comparisons.
3. **Feature ablation:** full; no Node2Vec; no job TF-IDF; no Skill Jaccard; no article temporal; no content embedding; name embedding versus article embedding aggregation. Distinguish fixed hyperparameters from retuned results.
4. **Stability:** repeat fixed configurations over declared seeds; report adjusted Rand or another noise-aware measure with its exact treatment of `-1`.

## Metrics and interpretation

Report silhouette, Davies–Bouldin, Calinski–Harabasz, HDBSCAN relative validity, full DBCV only if actually computed, cluster count, noise fraction, assignment coverage, cluster-size distribution, RELATED_TO pair split ratio, feature dimension and runtime. State whether noise is excluded for each metric. A higher silhouette with lower coverage is not automatically better.

Export all cluster memberships and a reviewer worksheet for semantic coherence, practical co-usage, label relevance and outlier appropriateness. LLM labels remain separate; no human score is to be invented.

## Isolation and blocking conditions

Use temporary research artifact paths and an isolated MLflow experiment with model registration disabled. Existing production MLflow/MinIO/Neo4j artifacts and champion remain read-only. The current clustering image is 3.69 GB and host memory headroom is limited; no grid search is justified until a bounded resource plan and fully versioned research input are available.

## Current checkpoint

No clustering grid search, fitting, tuning, or evaluation was run for this audit. The design and ID reconciliation are documentation/read-only work only. Broad search remains gated on human review of the EXP-02 ground truth and an approved budget/resource plan under the master prompt. After that checkpoint, freeze the input and inclusion rule, estimate runtime/memory, and request approval before launching the bounded research run.

# EXP-05 clustering resource plan

**Status: planning only. No training, tuning, MLflow write, or publication was performed.**

## Input and isolation requirements

- Freeze a research-only feature matrix and row manifest with SHA-256, source timestamp, inclusion rule, feature schema, and canonical technology IDs.
- Resolve whether the 214 IDs absent from December membership rows are eligible. If historical filtering parameters cannot be recovered, define a new inclusion rule and label the experiment as a new research snapshot.
- Keep serving Neo4j, current model artifacts, production MLflow, and MinIO read-only. Disable model registration and use a separate local artifact directory/experiment name.
- Do not use an LLM for clustering, labels, metrics, or analysis when deterministic methods suffice.

## Bounded first pass (proposal)

The host preflight reports 15.71 GiB RAM, 4 GiB VRAM, and 0.94 GiB free RAM at that earlier observation; the clustering image was 3.69 GB. Those measurements are stale for capacity guarantees and indicate insufficient headroom for a broad search.

Before any fit, close unnecessary local applications/services only if the operator chooses to do so, remeasure memory/disk, and run one small CPU-only smoke fit on a declared sample. Do not terminate services automatically. Proposed bounded design after separate approval:

1. One feature snapshot, one fixed seed, at most three selected algorithm configurations.
2. Fit sequentially, concurrency 1; no simultaneous embedding/clustering tasks.
3. Persist each configuration and metrics before moving to the next.
4. Abort on resource pressure; do not retry by expanding memory or using production state.
5. Only after review, estimate and authorize any larger stability/ablation grid.

No reliable runtime estimate can be supplied until feature dimensions, eligible row count, algorithms, and memory profile are frozen. Record peak RSS, wall time, CPU, and disk for the bounded smoke. No GPU use is assumed.

## Metrics

Report coverage, noise fraction, number and size of clusters, silhouette / Davies–Bouldin / Calinski–Harabasz with exact noise treatment, stability by declared seeds, and reviewer-coded coherence. A quality metric must not be interpreted independently of coverage. Do not infer that the 214 rows are noise.

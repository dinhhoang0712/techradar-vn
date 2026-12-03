# 07 — Research opportunities

**Based on runtime observed 2026-12-03.** Results below distinguish work possible now from work that requires data writes or external inference.

| Priority / study | Can start now? | Data and access | Change/inference risk | Metrics | Research output |
|---|---|---|---|---|---|
| 1. Analytics data-quality and freshness profile | Yes, read-only SQL | `tech_analytics` (1,662 rows, 438 technologies), `dp_pipeline_runs`, processed articles/jobs | No writes; no LLM | Month coverage, zero-job months, source freshness, duplicates, completeness, outlier rates | Data-quality section and trusted evaluation cutoff |
| 2. Knowledge Graph completeness/connectivity | Yes, read-only Cypher | 6,417 nodes, 19,761 relationships; Article/Job/Company/Technology/Skill labels | No writes | Degree distribution, isolates, missing properties, Job→Company coverage (859/860), Job→Technology/Skill coverage, duplicate entities | KG health and GraphRAG readiness report |
| 3. Hybrid Graph RAG ablation | Prepare now; execution needs explicit inference approval and reviewed ground truth | Existing `scripts/evaluate_rag.py`, Neo4j graph/vector data, PostgreSQL analytics | Each run invokes the configured LLM; script logs results/artifacts to MLflow | Recall@K, MRR, nDCG, faithfulness, answer relevance, latency p50/p95, answered rate, token/cost | Comparative study of vector-only, graph, SQL, expansion, selector, reranker |
| 4. Neo4j versus Qdrant retrieval comparison | Not fair yet; prepare corpus alignment | Neo4j has 4,314 768-dim Article embeddings; Qdrant has 240 Article points and 0 Job points | Aligning/upserting corpus writes Qdrant; worker pipeline must be run under an approved plan | Recall@K/nDCG, p50/p95 latency, memory, index build time, filter quality | Vector-backend comparison on a shared dataset |
| 5. Clustering artifact recovery and quality evaluation | Diagnostic is possible now; restore/retrain requires approval | MinIO is healthy but expected `best_labels.parquet` for tag `2026-07-25-1009` is absent | Restore/retrain writes MinIO artifacts and may run a training/LLM pipeline | Artifact completeness, coverage, silhouette/DBCV, stability, human-label agreement | Reproducible clustering release and report enrichment |
| 6. Kafka pipeline freshness and backlog | Snapshot is available now; live throughput needs controlled workers | 9 application topics; offsets include 1,076 raw/extracted articles and 1,364 article-vector records; all groups inactive | Starting workers can consume messages and write Neo4j/Qdrant/Postgres | End-to-end lag, throughput, retries, dead-letter/error rate, source-to-index delay | Data lineage and ingestion reliability study |
| 7. Runtime capacity baseline | Initial snapshot available; benchmark requires a controlled run | RAG, Neo4j, PostgreSQL, Kafka, Qdrant resource stats | Load tests may affect service latency and CPU/RAM; keep isolated and approved | API/retrieval p50/p95, CPU/RAM, DB query time, queue lag, concurrent throughput | Bottleneck and sizing report |

## Immediate read-only work

1. Profile monthly analytics and compare `tech_analytics` against processed-job coverage before using newer months as ground truth. The current table spans 2013-04 to 2026-12; 2026-08 through 2026-12 show zero aggregate jobs despite article rows.
2. Quantify graph missingness, node degree, isolates, and edge coverage without returning user/article text.
3. Confirm clustering object/key configuration and snapshot version metadata through MinIO list/head calls only.

## Evaluation caveats

- The RAG evaluation script has a draft question/ground-truth set; several values are anchored to July 2026 and require domain review.
- The local metric mode still runs the RAG generation pipeline and logs results to MLflow; it is not inference-free.
- The RAGAS mode now takes its Groq judge model from `LLM_MODEL`; the active runtime value is `openai/gpt-oss-120b`. RAGAS evaluation itself was not run as part of this audit.
- No full RAG benchmark or load test was run during this audit.


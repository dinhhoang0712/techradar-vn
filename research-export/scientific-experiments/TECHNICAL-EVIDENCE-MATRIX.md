# Technical evidence matrix

Observation date: `2026-12-03` (Asia/Saigon)  
Repository commit: `494b4167848240d00e422ed24d8b163b50a2a9d5`

| Area | Available evidence | Status | Limits |
|---|---|---|---|
| Preflight and environment | `00-PREFLIGHT-REPORT.md`, `01-EXPERIMENT-MANIFEST.json` | RUNTIME_VERIFIED for the recorded checks | Point-in-time report; host memory is constrained and provider quota was not checked. |
| Software tests | `EXP-01/test-summary.csv`, failure analysis and raw JUnit reports | RUNTIME_VERIFIED for executed checks; PARTIAL for Java integration | Data Platform, clustering and Web suites pass; RAG has 4/97 failures; Java non-integration has 7 errors and 7 skipped; Java integration did not complete because Kafka is unavailable at localhost:9092; Ruff has 39 lint errors and 20 formatting findings. Some source/test fixes exist in the working tree and are not committed. |
| RAG benchmark | `EXP-02/rag_benchmark.jsonl`, CSV and split files | DOCUMENTATION_ONLY / DRAFT | 60 question candidates; answers, answerability and evidence annotations remain unset. No row is approved ground truth. |
| RAG ablation | `EXP-03/experiment-plan.md`, `estimated-api-cost.md` | DOCUMENTATION_ONLY; NOT_RUN | Branch isolation and corpus snapshot are not verified. No inference requests or spend occurred. |
| RAG quality/performance | No experiment outputs | NOT_RUN | Depends on reviewed ground truth and an approved, measured pilot. |
| Clustering | `EXP-05/experiment-analysis.md` | READ_ONLY_ID_RECONCILIATION; GRID_SEARCH_NOT_RUN | All 167 membership IDs are present among 381 raw IDs; the other 214 have no membership. Why they were excluded is UNKNOWN because matching run parameters/metadata are absent. No frozen research snapshot, fitting, tuning, or research MLflow run. Grid search remains behind ground-truth and budget review. |
| Knowledge graph and data quality | `EXP-06/kg-health-audit.json`, `current-coverage-audit.json`, `kg-statistics.csv`, `relationship-review-sheet.csv` | RUNTIME_VERIFIED_READ_ONLY for reported checks | Article embedding is 4,314/4,314 at 768 dimensions; the 768-dimensional cosine vector index is ONLINE. Relationship samples omit entity values and remain pending source review; direct edge-level source IDs are absent. |
| Data provenance | `EXP-06/analytics-lineage-analysis.md`, `relationship-provenance-analysis.md`, `current-coverage-audit.json` | RUNTIME_VERIFIED_READ_ONLY for aggregates and linkage counts | August–December 2026 analytics row-level lineage remains UNKNOWN. Bronze/Silver matches are partial and do not trace contributions to monthly aggregates. Stored counts are not market measurements. |
| Visualizations and final report | No experiment-derived figures or final synthesis | NOT_RUN / NOT_CREATED | Do not create metric plots until there are measured experiment results. |

## Working tree provenance

The initial preflight manifest says the repository was clean before the research folder was created. The current working tree also contains modifications to `graph_features.py`, `test_model_lifecycle.py`, and `LiveMetricsPanel.test.tsx`; these are described in `EXP-01/SOURCE-CHANGES.md`. They have not been committed, and the evidence artifacts identify the audited base commit rather than a new commit containing these modifications.

# Research progress

**Updated:** 2026-12-03 (Asia/Ho_Chi_Minh)  
**Workspace:** `D:\Dev\project\tech-radar`

## Research phases

| Phase | Status | Evidence |
|---|---|---|
| 1. Repository discovery | Complete | `01-project-overview.md`; repo/module inventory |
| 2. Architecture reverse engineering | Complete | `02-system-architecture.md`, `07-backend-frontend.md` |
| 3. Data and Knowledge Graph | Complete | `03-data-engineering.md`, `04-knowledge-graph.md` |
| 4. AI/RAG deep dive | Complete | `05-hybrid-graph-rag.md` |
| 5. ML and evaluation audit | Complete | `06-ai-ml-analysis.md`, `09-experimental-evaluation.md` |
| 6. Optimization and research gaps | Complete | `10-optimization-and-research-gaps.md` |
| 7. Technical evidence | Complete | `11-technical-evidence-index.md` |
| 8. Integrated academic report | Complete | `00-final-research-report.md` |
| Docker/runtime audit | Complete with rebuild addendum | `runtime/` reports, `12-runtime-findings.md`, `13-rebuild-runtime-addendum.md` |

## Current conclusions

- TechRadar VN has implemented web, Spring API, Python RAG/clustering, data pipeline, Neo4j graph and optional Qdrant/observability services.
- Hybrid Graph RAG uses a rule-based selector and conditional Neo4j vector/graph plus PostgreSQL analytics retrieval.
- Existing RAG and clustering metrics are small, historical or proxy-based; they are not sufficient for broad quality claims.
- Docker images built successfully; main HTTP health checks returned 200 after startup.
- Clustering serves snapshot `2026-07-25-0841`; its attempted retrain failed in stage 03 with an SQLAlchemy pool import error under SQLAlchemy 2.1.9.
- `RUN_JOBS_ON_START=true` caused data synchronization and analytics writes during startup; job results/errors are documented in `13-rebuild-runtime-addendum.md`.
- No unit/integration test suite, fresh RAG benchmark, chat inference or crawler run was performed in this phase.

## Remaining technical work

1. Resolve and pin a compatible DVC/SQLAlchemy dependency combination, then verify clustering retraining through artifact publication and health reload.
2. Reconcile Groq structured output handling in technology deduplication.
3. Prepare a reviewed RAG query set with evidence labels and measure retrieval, answer quality, latency and token usage.
4. Audit the graph after startup sync/enrichment with aggregate read-only queries and measure coverage/duplication.
5. Decide whether automatic startup jobs should remain enabled for routine development starts.

These items are follow-up work; this report records findings and experiment designs without changing application source or database schema.

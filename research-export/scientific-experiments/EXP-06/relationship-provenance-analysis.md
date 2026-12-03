# EXP-06 relationship provenance audit

**Observation:** 2026-12-03, read-only Neo4j inspection. Counts and property keys are in `current-coverage-audit.json`.

## Source paths identified in code

| Relationship | Writer or derivation | Runtime provenance evidence | Remaining limitation |
|---|---|---|---|
| `MENTIONS` | `gold/neo4j_article_sync.py` writes Article-to-Technology edges from `dp_processed_articles`; Article stores an `id`, `url`, and `source_platform`. | 8,294 Article-to-Technology edges; 8,293 endpoints have a source URL. | The edge itself has no source key. One endpoint URL/ID must be checked against source rows to validate an individual edge. |
| `REQUIRES` | `gold/neo4j_job_sync.py` writes Job-to-Technology edges from `dp_processed_jobs`. | 3,887 Job-to-Technology edges; 3,881 endpoints have a source URL. | The edge has no source key; six edges have no job URL. The job table has no posting-date field. |
| `POSTED_BY` | `gold/neo4j_job_sync.py` links the synchronized Job and Company nodes. | 859 edges; edge has no properties. | Company/job source record linkage is implicit in endpoint IDs and sync code. No source identifier is stored on the edge. |
| `USES` | `gold/neo4j_enricher.py` derives company-technology pairs from article co-mentions and job requirements. | 2,956 edges; 2,909 have `evidence_count`; keys include `first_seen` and `last_updated`. | Counters and dates do not identify which source rows contributed. Re-running enrichment increments counters. |
| `RELATED_TO` | `gold/neo4j_enricher.py` derives technology pairs from shared Article mentions. | 1,419 edges; `co_mention_count` is present on some edges. | No article IDs or article-level evidence list is retained; counts can change on rerun. |
| `BELONGS_TO`, `NEAR_CLUSTER` | ML Clustering writeback from a fitted/published assignment artifact. | 117 and 63 edges, respectively; keys are `score` and `updated_at`. | December `best_metrics.json`, `feature_meta.json`, and exact run parameters are missing; no matching run artifact verifies the edges. |

The source-level ETL paths can now be documented, so relationship provenance is no longer wholly unexplored. Individual edge lineage remains **UNKNOWN / PENDING REVIEW** because current direct edges do not carry source IDs, and derived/cluster edges cannot be tied to source rows or a reproducible model artifact from stored properties alone. The 15-row review sheet remains pending human review; no property values or entity names were exported.

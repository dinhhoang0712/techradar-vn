# EXP-06 idempotency analysis

**Method:** static inspection only. No ETL, graph synchronization, or repeated write operation was run against any database.

| Path | Observed write pattern | Assessment |
|---|---|---|
| `gold/neo4j_enricher.py` — `RELATED_TO.co_mention_count` | `MERGE` relationship, then increment `co_mention_count` on match | Relationship identity is deduplicated, but rerunning the enrichment increments the count again. Not idempotent. |
| `gold/neo4j_enricher.py` — `USES.evidence_count` | `MERGE` relationship, then increment `evidence_count` on match | Repeated enrichment changes the count. Not idempotent unless each source observation is deduplicated separately. |
| `gold/neo4j_enricher.py` — Technology `mention_count` and derived scores | Recomputed from current graph counts and assigned with `SET` | Appears idempotent for a fixed graph state; execution was not experimentally repeated. |
| `gold/neo4j_job_sync.py` — Job/Company and relationships | Uses `MERGE` on identifiers and relationship patterns | Entity/edge creation is designed to avoid duplicates; side-effect counters elsewhere in the sync path mean the whole job is not proven idempotent. |
| `gold/neo4j_job_sync.py` — Skill `mention_count` | `MERGE` Skill, then unconditional `SET mention_count = coalesce(...) + 1` | Repeated sync increments the counter even when the skill node exists. Not idempotent. |
| `gold/neo4j_article_sync.py` — Article/Technology and relationships | Uses `MERGE`; Technology `mention_count` increments only `ON CREATE` in the inspected query | Structural creation is designed to be idempotent; full pipeline idempotency is not runtime-verified. |

No production or isolated ETL rerun was performed. These findings describe source patterns, not measured before/after database behavior.

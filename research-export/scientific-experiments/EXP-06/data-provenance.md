# EXP-06 data provenance notes

Observation dates are kept with each claim because the sources are not a single atomic snapshot.

## Verified lineage

- The runtime database observation in `research-export/evidence-audit/16-RUNTIME-DATABASE-EVIDENCE.md` recorded Neo4j aggregate counts, PostgreSQL monthly analytics, migration history, and Qdrant metadata at `2026-12-03T13:14:13+00:00`.
- That database evidence records Flyway development seed migrations V900–V906 as applied between June 26 and July 24, 2026. Source SQL for V904 and V906 is preserved under `research-export/evidence-audit/source-artifacts/runtime/`.
- The same audit found formula-based historical analytics seeds ending before August 2026. A later read-only refresh at `2026-12-03T23:42:54+07:00` measured August–December aggregates and current Bronze/Silver linkage; per-aggregate row-level source lineage remains unknown. See `analytics-lineage-analysis.md`.
- The read-only Neo4j health audit in `kg-health-audit.json` ran at `2026-12-03T14:14:57+07:00`. A separate read-only coverage refresh at `2026-12-03T23:42:54+07:00` measured Article embedding and vector-index coverage, source endpoint fields, and relationship property-key coverage. See `current-coverage-audit.json`.
- The refresh found 4,314/4,314 Article nodes with 768-dimensional embeddings and an ONLINE 768-dimensional cosine index. It also found missing source identifiers on some Article, Job, and relationship records; counts are in `current-coverage-audit.json`.

## Interpretation limits

- Stored monthly aggregates are database values, not independently verified labor-market observations.
- `job_count = 0` does not establish that market demand was zero.
- Runtime node and relationship counts are point-in-time counts and should not be merged with the earlier audit's other snapshots without their observation times.
- Relationship writer paths and current relationship property coverage are documented in `relationship-provenance-analysis.md`. Direct edge-level source IDs and human verification of sampled relationships are still missing.
- Bronze/Silver record linkage is partial: 4,264/4,266 Silver articles and 944/947 Silver jobs match Bronze by ID or source URL, but Silver article `bronze_path` is null throughout. This does not establish which source records contributed to each `tech_analytics` month.

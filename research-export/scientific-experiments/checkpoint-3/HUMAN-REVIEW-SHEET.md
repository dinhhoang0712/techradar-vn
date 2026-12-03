# Human review sheet — six pilot questions

All six rows in `PILOT-GROUND-TRUTH.jsonl` are `MACHINE_VERIFIED_PENDING_HUMAN_REVIEW`. This sheet has no reviewer names/signatures and does not imply approval.

For each candidate, review the cited query and result against corpus identity `rag-corpus-2026-12-04-c480c37bf2ade518`.

| ID | Reviewer decision needed |
|---|---|
| SEM-01 | Confirm the body excerpts support each listed theme; decide whether these internal article records are representative enough for the semantic category. Exclude the demo article. |
| TEC-01 | Confirm the PostgreSQL and Neo4j IDs match, Python is present in the source requirement, and the exact `REQUIRES` and `POSTED_BY` triples are relevant. |
| COM-01 | Confirm the three job-specific Hà Nội values and company IDs. Decide whether slug IDs are adequate canonical scoring keys and whether the three-item qrel pool is acceptable as non-exhaustive. |
| MUL-01 | Confirm all cited co-required technologies belong to the same posting. Interpret the source’s alternative wording correctly; do not score every technology as simultaneously mandatory. |
| SQL-01 | Confirm exact month-to-value mapping. Decide whether `job_count` and `article_count` are appropriate snapshot fields while keeping their meaning/provenance caveat visible. |
| UNA-01 | Confirm the inspected DB/graph/vector corpus is the complete evaluation evidence scope. Confirm historical projections do not count as direct evidence of guaranteed company hiring plans. |

Reviewer actions:

1. Mark each row `APPROVE`, `REVISE`, or `REJECT` in a separate signed review record.
2. If changing an answer, evidence set, wording, or query, create a new dataset revision and checksum; do not overwrite the fingerprinted draft.
3. Only an actual reviewer may set `HUMAN_REVIEWED`, with reviewer identity and timestamp recorded outside this unsigned template.
4. Pilot authorization is separate. Even after review, the current rate-limit config keeps API calls disabled until a human confirms Free Plan, live quotas, zero-cost state, and pilot approval locally.

# EXP-02 benchmark candidate set: dataset card

## Status

**DRAFT — question-only candidate set; not an evaluation benchmark yet.** The script builds 60 candidate questions across six categories, stratified into 12 development and 48 held-out candidates. All rows intentionally carry null answers/answerability and empty evidence annotations. This prevents stale July ground truth or unsupported market claims from being silently reused.

## Intended use

Use the candidates to select and refine questions for a future Hybrid Graph RAG evaluation. Before scoring, each row needs independent read-only evidence from the frozen corpus, populated answerability and expected answer, source IDs/triples/SQL values, timestamps, and reviewer notes. The held-out partition must remain untouched during implementation tuning.

## Categories

| Category | Candidates | Development | Held out |
|---|---:|---:|---:|
| Semantic knowledge | 10 | 2 | 8 |
| Technology and job retrieval | 10 | 2 | 8 |
| Company and location retrieval | 10 | 2 | 8 |
| Multi-hop comparison | 10 | 2 | 8 |
| SQL and time-series analytics | 10 | 2 | 8 |
| Unanswerable or insufficient evidence | 10 | 2 | 8 |
| **Total** | **60** | **12** | **48** |

## Snapshot and provenance

The intended target is runtime snapshot `2026-12-03-1135`, identified by the existing clustering health endpoint. That tag does not by itself identify a complete RAG corpus snapshot: Neo4j, article vectors, job records and monthly SQL aggregates have separate provenance. For that reason each candidate is marked `NOT_VERIFIED`; evidence timestamps and source IDs remain empty.

The questions are authored candidates, not sampled observations. They contain no copied answer metrics and make no claim about market conditions.

## Limitations and release criteria

- No candidate is eligible for generation, retrieval scoring, or RAGAS until evidence and answerability are independently checked.
- All 60 require domain review; none is `HUMAN_REVIEWED`.
- The fixed split is for workflow planning only. Reassign candidates before evaluation if near-duplicate leakage is found.
- SQL items must explicitly report missing-month/provenance caveats. `job_count = 0` must not be equated with zero market demand.
- Company items require entity-resolution review because duplicate legal entities exist.
- Unanswerable candidates must be supported by a documented absence/insufficient-evidence reason, not by an empty retrieval result alone.

# Missing or blocked evidence

Status at `2026-12-03` (Asia/Saigon), evidence baseline commit `494b4167848240d00e422ed24d8b163b50a2a9d5`. A later runtime refresh is recorded in `RUNTIME-UPDATE-2026-12-03.md`.

## Completed or partially completed

- Preflight report and manifest exist. Provider-call evidence includes a partial historical Groq pilot and a separate failed OpenAI attempt. No migration, seed operation, crawler, training, model publication or production write was performed during the configuration refresh.
- EXP-01 now has executed RAG, Java, and Ruff results in addition to Data Platform, ML Clustering, and Web. RAG is 93/97 with four recorded baseline failures. The Java non-integration suite ran 1,249 tests with 7 errors and 7 skipped; the full integration suite remains blocked by Kafka listeners targeting `localhost:9092`. Ruff 0.9.9 reports 39 lint errors and 20 files needing formatting. See `EXP-01/test-failures.md`.
- EXP-02 has 60 DRAFT candidates and a category-stratified 12/48 development/held-out split. Ground-truth evidence and human review are incomplete.
- EXP-03 has a design, lower-bound request counts, an interrupted historical Groq pilot (20/36 rows, 19 responses with usage metadata), and a separate OpenAI attempt (20/36 rows: 19 quota errors, one abstention, no usage metadata).
- EXP-05 has a design plus read-only ID reconciliation. All 167 membership IDs occur in the 381 raw IDs; 214 raw IDs have no membership, but the exclusion cause is unknown. No research snapshot, fit, tuning or cluster evaluation was performed.

## EXP-06 status and remaining gaps

The existing KG health audit ran at `2026-12-03T14:14:57+07:00` in a read-only, resource-limited container. Its machine-readable summary and a 15-row structural relationship sample are now saved. It reported no unknown relationship types or orphan Technology/Company nodes, 99.2% Technology category coverage, 83.5% usable PageRank coverage, one garbage-job candidate, and 11 Company near-duplicate heuristic groups. Candidate names and titles were intentionally omitted from the export; do not merge or delete based on the heuristic.

The EXP-06 outputs exist, with these qualifications:

- `kg-health-audit.json`, `current-coverage-audit.json`, `kg-statistics.csv`, and `relationship-review-sheet.csv` contain read-only runtime results. Article embedding coverage is 4,314/4,314 at 768 dimensions, and the matching cosine vector index is ONLINE; this does not establish retrieval quality.
- Relationship writer paths and property coverage are documented, but individual edge provenance is UNKNOWN where source IDs/evidence lists are absent; the anonymized 15-row review sheet remains PENDING human review.
- `analytics-monthly-coverage.csv` and `analytics-lineage-analysis.md` contain refreshed aggregates and Bronze/Silver linkage counts. August–December 2026 row provenance remains UNKNOWN; those linkage counts do not identify which records contributed to each monthly aggregate.
- `idempotency-analysis.md` is static source analysis only; no ETL rerun or isolated write fixture was executed.
- Embedding coverage/dimensions and vector index metadata are now measured in `current-coverage-audit.json`: 4,314/4,314 Article nodes have 768-dimensional embeddings and `article_embedding_index` is ONLINE with cosine similarity. This establishes stored coverage/index state, not retrieval quality. PageRank distribution and cluster relationship coverage beyond recorded edge counts remain incomplete.

## Pilot and approval checkpoint

The master prompt asks for a small development pilot before requesting approval. The historical Groq pilot is archived separately and remains interrupted at 20/36 planned rows. It must not be mixed with an OpenAI run.

The ignored root `.env` currently selects `openai` / `gpt-6.2-sol` and contains no Groq key. A separate OpenAI pilot attempt is recorded in `EXP-03/pilot-results.jsonl`: 19/20 rows failed with `429 insufficient_quota`; one abstained without usage metadata. On `2026-12-04`, one Groq smoke returned HTTP 401; a second returned HTTP success with 78 input / 8 output tokens but empty message content. The second request confirms credential acceptance only; neither was a RAG pilot. The credential pasted in chat is exposed and should be rotated before long-term use.

The RAG image now starts healthy and can reach Neo4j. The pilot runner is bounded to 36 planned generation calls (six draft questions across six variants), one attempt per row, and a 256-token output cap. The generator can retry selected errors, so actual requests may exceed the planned count if that path is used outside the research runner. Actual token usage and dollar cost remain UNKNOWN until a safe run is completed.

The development questions remain DRAFT. The runner now requires one `HUMAN_REVIEWED` question per category before sending any request; no current candidate meets that requirement. Review the questions and evidence, place a rotated Groq credential in the ignored root `.env`, run the bounded pilot, and present measured usage/cost for review. Obtain user approval before the full held-out benchmark. No RAGAS evaluation, held-out scoring, broad clustering grid search, production write, or publication has occurred.

## Exact items to resolve before continuing

1. Rotate the Groq credential pasted in chat before long-term use. The alternate credential passed a one-request connectivity smoke, but is not stored in `.env`. Set a rotated key in the ignored root `.env` with `LLM_PROVIDER=groq` and model `openai/gpt-oss-120b` when ready. The Groq pilot remains `NOT_RUN`.
2. Human-review and approve the EXP-02 answer/evidence ground truth. Until then, pilot results are engineering-only and cannot support quality claims.
3. Review the pilot cost estimate and measured usage after the bounded pilot; explicitly approve any paid held-out benchmark, large RAGAS run, or broad clustering grid search before those runs.
4. Fix the four RAG baseline failures (three calendar month-end defects and one test-fixture call-capture defect) in a separate remediation pass, then rerun RAG tests.
5. Repair the seven Java unit-test errors and provide a Kafka test service or disable Kafka listeners in the integration-test profile before claiming full Java integration coverage.
6. Resolve Ruff's 39 lint findings and format the 20 flagged files, then rerun both CI checks.
7. EXP-06 still lacks human source review for relationship provenance and row-level Bronze/Silver lineage for August–December 2026 aggregates. For EXP-05, all 167 membership IDs map into the 381 raw IDs; 214 raw IDs have no membership, and missing run metadata prevents identifying the exact exclusion cause. Matching snapshot metrics/artifacts are absent.

## Other unresolved evidence

- The runtime clustering health observation identifies snapshot `2026-12-03-1135`. All 167 membership IDs are present in the 381-row raw artifact; 214 IDs have no membership. The exact eligibility/exclusion cause is UNKNOWN.
- December clustering parameters and matching `best_metrics.json` / `feature_meta.json` are NOT_FOUND. Do not attribute current configuration files to that snapshot.
- Analytics from August through December 2026 have unresolved row-level provenance. Do not infer market demand from zero stored `job_count`.
- Existing `research-export/evidence-audit/` files contain historical observations from different timestamps and, in one matrix, a different commit. Cite them with their own observation metadata rather than treating them as produced by the current experiment run.
- Required outcome-based outputs remain absent because their experiments were not run: RAG evaluation metrics, result plots, statistical analysis, and EXP-05 result artifacts. The final report, limitations report, source-change report, and this blocker report are now present; these documents do not substitute for missing experiment results.

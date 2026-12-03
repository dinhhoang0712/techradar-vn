# Final experiment report — TechRadar VN

**As of:** 2026-12-03 (Asia/Saigon)  
**Evidence baseline:** `494b4167848240d00e422ed24d8b163b50a2a9d5`  
**Working tree:** contains the documented research changes; no source changes were pushed.

## Executive summary

The initial research phase produced a preflight, isolated test evidence, a draft RAG benchmark, a partial historical Groq engineering pilot, a clustering experiment design, and a read-only knowledge-graph/data audit. On 2026-12-03, the shared LLM configuration was aligned across RAG, ML Clustering, and Data Platform; all three images built successfully, and the updated RAG service was recreated and returned healthy.

No OpenAI inference request was sent in this service refresh. A credential is present in the ignored root `.env`, but a key previously pasted into chat is treated as exposed and rotation cannot be confirmed. Therefore there is no new OpenAI pilot result, no measured OpenAI cost, and no provider-authentication claim.

The research phase is **partially complete**. The dataset and evidence review remain drafts; the completed Groq pilot is interrupted and must remain separate from any future OpenAI run. A fresh OpenAI pilot is blocked until the previously exposed credential is rotated. The full held-out benchmark, large RAGAS evaluation, and broad clustering search remain behind the master prompt’s ground-truth and budget review checkpoint.

## Experiment status

| Experiment | Status | Evidence and interpretation |
|---|---|---|
| EXP-01 — software/runtime validation | `PARTIAL; blockers identified` | Data Platform 98/98, ML Clustering post-fix 84/84, and Web post-fix 97/97 passed. RAG is 93/97 with four baseline failures. Java non-integration run: 1,249 tests, 7 errors, 7 skipped; integration run stalls on Kafka listeners pointed at missing localhost:9092. Ruff 0.9.9 reports 39 lint errors and 20 files needing formatting. Details are in `EXP-01/test-failures.md`. |
| EXP-02 — RAG benchmark dataset | `DRAFT` | 60 candidate rows split into 12 development and 48 held-out rows. Ground truth and evidence annotations are not human reviewed; do not score answer quality or treat the split as approved. |
| EXP-03 — controlled RAG ablation | `PARTIAL / NOT READY FOR QUALITY CLAIMS` | A prior Groq run produced 20/36 rows and 19 generation responses with usage metadata. It is archived separately. The fresh OpenAI development pilot is `NOT_RUN`. |
| EXP-04 — RAG quality/performance | `NOT_RUN` | No reviewed answer/evidence ground truth and no qualifying OpenAI pilot. No RAGAS or held-out scoring was run. |
| EXP-05 — technology clustering | `DESIGN ONLY` | The analysis and isolation plan exist. No research snapshot, algorithm comparison, grid search, or cluster-quality run was performed. |
| EXP-06 — KG and data quality | `PARTIAL / READ-ONLY` | Runtime counts, relationship sample, analytics coverage, provenance notes, and static idempotency analysis are present. Relationship provenance and several graph/vector coverage checks remain unresolved. |

## Service configuration and runtime

The application LLM consumers use the shared root `.env` names `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY`, and `LLM_MAX_OUTPUT_TOKENS`. Current observed values are provider `openai`, model `gpt-6.2-sol`, key present, and output cap 1,024. The key value is intentionally absent from this report.

The three relevant images (`ai-rag-core`, `ml-clustering`, and `data-platform`) built successfully. Only `ai-rag-core` was recreated. Its container health is `healthy`; `GET /health` reported `status=ok` and `neo4j=true`. This verifies application startup and configured environment loading, not API authentication or generation.

No scheduler, crawler, ingestion, retraining, publish, migration, benchmark, RAGAS evaluation, or production write was started. The post-start free host RAM observation was approximately 0.89 GiB, so ML Clustering and Data Platform were left stopped.

## Scientific interpretation

The available evidence supports reporting software-test outcomes and selected runtime/graph-structure observations with their stated limitations. It does not support claims that one RAG variant is better, that the system has a measured RAGAS score, that current stored job counts represent market demand, or that the December clustering state is reproducible from the tracked parameters.

The interrupted Groq pilot is operational evidence only. Its provider, model, and partial rows differ from the planned OpenAI run and must not be pooled with it. DRAFT benchmark answers cannot serve as quality ground truth.

## Checkpoint

Before any new provider request, rotate the credential that was pasted into the conversation and replace the root `.env` value locally. Then run only the bounded six-question development pilot and record actual response usage. Review the draft questions, evidence, request count, and measured cost before seeking approval for any held-out benchmark. User approval is required before the full held-out benchmark, large RAGAS run, or broad clustering grid search.

See [MISSING-OR-BLOCKED.md](MISSING-OR-BLOCKED.md), [EXPERIMENT-LIMITATIONS.md](EXPERIMENT-LIMITATIONS.md), and [RUNTIME-UPDATE-2026-12-03.md](RUNTIME-UPDATE-2026-12-03.md) for evidence boundaries and remaining work.

## EXP-05/06 read-only audit addendum

This addendum incorporates the later read-only refresh observed at `2026-12-03T23:42:54+07:00`; it supersedes earlier statements in this report that these coverage checks were not measured.

- **EXP-05:** ID reconciliation confirms that all 167 December membership IDs occur among the 381 raw technology IDs. The other 214 raw IDs have no membership. The precise filtering/eligibility cause remains unknown because matching run parameters and feature metadata are missing. No clustering grid search, fit, tuning, or quality evaluation was run. Continue to hold the broad search behind the master prompt's ground-truth and budget review checkpoint.
- **EXP-06 embeddings/index:** 4,314/4,314 current Article nodes have 768-dimensional embeddings. `article_embedding_index` is ONLINE for `Article.embedding` with 768 dimensions and cosine similarity. This is point-in-time storage/index coverage, not retrieval-quality evidence.
- **EXP-06 relationship provenance:** writer paths and runtime property coverage are documented in `EXP-06/relationship-provenance-analysis.md`. Direct edges lack source IDs; derived and clustering edges retain only partial counters/timestamps/scores. Individual edge lineage remains UNKNOWN and the anonymized relationship review sheet remains pending human review.
- **EXP-06 analytics lineage:** the August–December stored article aggregate sums are 41, 45, 39, 31, and 0, while current graph mention-edge counts are 39, 39, 37, 27, and 30. The current 5,208-row Bronze catalog covers June 29–July 24 only; 4,264/4,266 Silver articles and 944/947 Silver jobs match Bronze by ID or source URL, but this does not connect source records to individual monthly aggregates. Row-level lineage remains UNKNOWN. August–November job sums are zero without dated Job fields; December's 4,045 is a current snapshot sum, not a verified posting-month count.

See `EXP-05/experiment-analysis.md`, `EXP-06/current-coverage-audit.json`, and `EXP-06/analytics-lineage-analysis.md` for full methods and counts.

## EXP-03 provider update

A separate OpenAI pilot attempt was made after the configuration refresh and before the Groq retry request: 20 of 36 planned rows were recorded; 19 returned quota errors and one returned an abstention, with no token usage metadata. It is preserved in `EXP-03/pilot-results.jsonl` and is not mixed with the historical Groq run. This update supersedes earlier statements above that no OpenAI pilot ran.

The pilot runner now supports the shared `groq` provider setting, writes timestamped provider-specific artifacts, and disables SDK retries to cap the planned pilot at 36 requests. It also requires one `HUMAN_REVIEWED` development question per category before it sends a request. No Groq pilot was run because development questions remain DRAFT, the root `.env` still selects OpenAI, and the pasted Groq key needs rotation. Groq currently lists `openai/gpt-oss-120b` at $0.33 per million input and $0.71 per million output tokens; using historical Groq token averages, the planned pilot estimate is approximately $0.0405, with actual input cost varying by retrieved context. Source: https://console.groq.com/docs/models.

### 2026-12-04 Groq authentication probe

The first direct Groq authentication smoke returned HTTP 401. A second smoke using the alternate credential returned HTTP success with model `openai/gpt-oss-120b`, reporting 78 input and 8 output tokens, but its message content was empty. This confirms the endpoint accepted the credential, not that answer generation is usable. Neither request executed the RAG pipeline or produced a pilot row. No credential was saved in the root `.env`; the configured provider remains OpenAI. Rotate the pasted credential before long-term use. Development ground truth still requires human review before the six-variant pilot.


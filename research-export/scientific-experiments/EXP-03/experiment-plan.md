# EXP-03 controlled Hybrid Graph RAG ablation plan

## Research questions

- RQ1: Does combining vector, graph and SQL retrieval improve answer quality over single-branch retrieval?
- RQ2: Does the rule-based strategy selector change quality and latency relative to static hybrid retrieval?
- RQ3: Does graph expansion improve evidence coverage for multi-hop questions?
- RQ4: Does unified reranking improve relevance of the assembled evidence?

## Variants and controls

| Variant | Vector | Graph | SQL | Selector | Expansion | Unified rerank |
|---|---|---|---|---|---|---|
| A Vector-only | On | Off | Off | Off | Off | Off |
| B Graph-only | Off | On | Off | Off | Off | Off |
| C Static hybrid | On | On | On | Off | Off | Off |
| D Adaptive hybrid | On | Selector | Selector | On | Off | Off |
| E Adaptive + expansion | On | Selector | Selector | On | On | Off |
| F Full adaptive | On | Selector | Selector | On | On | On |

The current `evaluate_rag.py` entry point takes one environment-selected variant and calls the actual answer pipeline; it does not constitute six isolated switches by itself. Before pilot execution, an isolated research-only orchestration layer must override all relevant settings and instrument each branch. Existing source supports selector, expansion and rerank settings, but vector/graph/SQL branch isolation needs explicit verification. A variant label alone is not evidence that the intended branch executed.

## Design

- Corpus target: one frozen, checksummed export; runtime December clustering tag alone is insufficient to version the whole RAG corpus.
- Questions: use only reviewed development rows from EXP-02 for the pilot. The current candidate set is not yet eligible because it lacks evidence and reviewed answers.
- Controls: one provider/model, prompt, embedding/reranker versions, temperature, token cap, top-K, context budget, timeout, code commit, hardware and retrieval configuration.
- Randomization: counterbalance variant order by question; record cache state and cold/warm status.
- Logging: question ID, expected/actual answer, contexts and source IDs, selected/executed/successful branches, per-stage and end-to-end latency, token use, errors, abstention and citations.
- Metrics: retrieval Recall/Hit/MRR/nDCG after evidence annotations; answer correctness/faithfulness with a declared judge; abstention performance; latency and token/cost. Local proxies must retain explicit proxy names.
- Repeats: pilot one pass per selected question and variant to find engineering issues. Main run may use three repeats if budget and capacity permit.

## Pilot readiness

**Pilot status: PARTIAL / INTERRUPTED.** The historical Groq attempt produced 20 of 36 rows, with 19 generation responses carrying token usage metadata; it is archived in `pilot-results-groq-interrupted.jsonl`. A later, separate OpenAI attempt produced 20 rows: 19 failed with `429 insufficient_quota`, and one returned an abstention fallback without token usage metadata. That attempt is in `pilot-results.jsonl`. Do not combine either attempt with a future provider run.

At the first recheck on `2026-12-03`, only 1.28 GiB host RAM was free. The nonessential clustering, MinIO and Qdrant services were stopped with user authorization; PostgreSQL and Neo4j were kept running. Free memory later rose to 3.19 GiB and a health-only RAG startup succeeded. The partial pilot was then stopped during the provider change. The RAG runner is not currently running.

Additional pilot limitations:

- The 12 development questions remain DRAFT, with no expected answers, evidence IDs or answerability annotations. The runner now enforces one `HUMAN_REVIEWED` question per category before any request; no candidate currently meets that condition.
- The archived Groq run used model `openai/gpt-oss-120b`, temperature `0.2`, and a 256-token research output cap. The runner supports a future isolated Groq run through the shared provider settings and writes timestamped provider-specific artifacts.
- The 12 development questions remain DRAFT, with no expected answers, evidence IDs or answerability annotations. The pilot cannot support answer-quality claims.
- The supplied key was not copied into `.env`; a replacement key is required before the configured OpenAI runner can send requests.

Next step: revoke the Groq key pasted into chat, add a rotated key to the ignored root `.env`, and have a domain reviewer mark one development question per category `HUMAN_REVIEWED` with its evidence fields complete. Then run the bounded six-variant pilot and record measured usage/cost. Keep results engineering-only until evidence review is complete; obtain approval before any full or held-out benchmark.

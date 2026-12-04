# Evidence-ID audit

## Finding

All 36 original records have empty `retrieved_evidence_ids` and
`prompt_evidence_ids`. The raw JSONL was not edited. The adapter could not
reliably emit canonical IDs because the source return shapes are inconsistent:

- Vector retrieval returns Neo4j `elementId(article)` rather than canonical
  `Article.id`; an element ID is database-local and requires a lookup before it
  can be used as a stable evidence key
  ([retriever.py](../../services/ai-rag-core/app/core/retriever.py)).
- Graph retrieval projections return names and content fields but omit `j.id`
  and `c.id`; the graph adapter also deduplicates results by title
  ([graph_queries.py](../../services/ai-rag-core/app/db/graph_queries.py)).
- SQL analytics retrieval selects month and metrics but omits analytics row
  `id` ([retriever_sql.py](../../services/ai-rag-core/app/core/retriever_sql.py)).
- Expansion triples are flattened subject/predicate/object strings without
  canonical source IDs; the pilot evidence collector only records IDs exposed
  by branch result objects
  ([run_rag_pilot_v2.py](../../research-export/scientific-experiments/pilot-v2/run_rag_pilot_v2.py)).

## Reconstruction

`EVIDENCE-MAPPING-RECONSTRUCTION.jsonl` has one supplemental record per answer.
Exact answer-referenced job IDs were matched from captured prompt titles and
companies, then cross-checked against read-only PostgreSQL/Neo4j evidence. For
SQL-01, the rendered December metric maps exactly to
`tech_analytics:13297`; July row `tech_analytics:1637` exists in the database
but is not rendered. The formatter sorts newest-first and emits only the latest
row, so the prompt loses July even though the retrieval branch received two
rows.

The reconstruction is limited to answer-referenced or decisive evidence. It is
not a complete inventory of every record in the long prompts: IDs were omitted
by the historical adapters, graph outputs can contain repeated titles, and
generated citations such as `[1]` are not stable database identifiers. Where
the mapping could not be established, the artifact says so rather than
guessing. Raw results remain unchanged.

The offline replay separately mapped vector `elementId()` candidates to
canonical article IDs for replay diagnostics. All five article candidates per
question were rejected by the replay threshold, and no article passage appeared
in the captured prompts. Replay IDs and scores are not treated as original-run
source logs.

No Recall@K, MRR, or nDCG is computed: reliable complete evidence-ID lists per
historical row and candidate-level relevance judgments are unavailable.

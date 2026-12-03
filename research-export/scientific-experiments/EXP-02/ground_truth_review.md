# EXP-02 ground-truth review queue

**Status: NOT READY FOR APPROVAL.** `build_candidate_benchmark.py` generates 60 DRAFT candidates with the required schema and a 12/48 category-stratified split. It intentionally leaves expected answers, answerability, relevant evidence IDs, graph triples, SQL values and evidence timestamps unset.

This is deliberate: the existing RAG evaluation script documents that its 13 historical answers were queried against a July 2026 state and need domain review; current runtime analytics have unresolved provenance for later months, and company names contain duplicate legal entities. Reusing those strings as current ground truth would violate the benchmark rules.

Review process for each candidate:

1. Query PostgreSQL in an explicit read-only transaction, Neo4j using `READ_ACCESS`, and source artifacts where relevant.
2. Record the exact query, result identifiers, timestamp and snapshot/provenance.
3. Set `answerable` only after the evidence is sufficient; explain abstention cases.
4. Draft the expected answer from source evidence, without querying the RAG answer endpoint.
5. Have a domain reviewer check correctness, entity ambiguity and wording.
6. Mark `MACHINE_VERIFIED` only after reproducible evidence capture. Keep `HUMAN_REVIEWED` exclusively for actual human sign-off.

No row is presented as approved ground truth in this export.

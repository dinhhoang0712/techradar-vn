# Experiment limitations

## Dataset and ground truth

- EXP-02 contains 60 draft candidates and a 12/48 development/held-out split. The questions do not yet have independently reviewed answers, relevant evidence IDs, or complete answerability annotations.
- No benchmark-quality result may be inferred from the candidate set or from the RAG system’s own answers.
- Any pilot before human review is limited to engineering behavior such as request success, logging, branch execution, latency, and token usage.

## RAG evidence

- The archived Groq pilot is interrupted at 20 of 36 planned rows. It is not a completed ablation and must not be merged with an OpenAI run.
- No OpenAI inference was sent during the 2026-12-03 image refresh. The configured key is present, but the previously pasted credential is considered exposed and its replacement status is unknown.
- API access, model availability, quota, and account billing were not checked. Provider-specific token pricing and dollar cost remain unknown.
- No RAGAS, held-out benchmark, statistical comparison, or quality/latency trade-off analysis was run.
- Current RAG runtime health verifies service startup and Neo4j connectivity only. It does not verify LLM generation.

## Clustering

- No research-only frozen dataset, algorithm comparison, representation comparison, feature ablation, hyperparameter search, or stability analysis was completed.
- The active December runtime tag lacks a matching local DVC lock/cache and supporting metrics/feature metadata. The current tracked configuration must not be retroactively assigned to that snapshot.
- No MLflow champion, production model, cluster relationship, or production dataset was modified.

## Knowledge graph and analytics

- The KG audit is read-only. Relationship sample provenance is unknown or pending review; co-occurrence is not causal evidence.
- Article embeddings are present on 4,314/4,314 current Article nodes at 768 dimensions, and the matching Neo4j cosine vector index is ONLINE. This is current point-in-time coverage, not historical coverage or retrieval-quality evidence. Relationship/source endpoint gaps and human review remain.
- Monthly analytics aggregates for August–December 2026 lack row-level Bronze/Silver provenance. Bronze/Silver matches are partial and do not map source rows to aggregate contributions. Stored `job_count=0` does not establish zero hiring demand.
- Clustering ID reconciliation shows that all 167 membership IDs are in the 381-row raw artifact, leaving 214 raw IDs without membership; the exact exclusion rule remains unknown. The grid search was not run pending the ground-truth and budget checkpoint.
- Static idempotency inspection is not a repeated ETL test. No production ETL rerun was performed.

## Software validation

- The completed Data Platform and ML Clustering suites use mocks or isolated, network-disabled containers; they do not certify external services or production behavior.
- Web tests use local mocks.
- RAG, Java backend, and Ruff checks have now run. RAG is 93/97 with four recorded defects; the Java non-integration suite has seven Mockito test errors and integration execution remains incomplete due Kafka test configuration; Ruff 0.9.9 reports 39 lint errors and 20 files needing formatting. See `EXP-01/test-failures.md`.

## Environment and reproducibility

- The image builds used the working tree after the evidence baseline commit. Changes remain local and uncommitted.
- Host free RAM was approximately 0.89 GiB after RAG startup; CPU-only RAG behavior and service latency under this constrained host are not characterized.
- No API secret is included in the research export. The `.env` remains local and Git-ignored.


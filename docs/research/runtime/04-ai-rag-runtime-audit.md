# 04 — AI/RAG runtime audit

**Audit date:** 2026-12-03.

## AI service and model state

`techradar-rag` runs FastAPI on port 8000. Runtime settings were read with secrets excluded:

| Component | Runtime setting/evidence | Result |
|---|---|---|
| LLM | Groq, `openai/gpt-oss-120b`; key configured (value withheld) | Startup configuration present |
| Embedding | `intfloat/multilingual-e5-base`, 768 dimensions | Loaded on CPU; matches Neo4j stored-vector size |
| Reranker | ONNX, `woxpas-ai/bge-reranker-v2-m3-onnx` | Warmup completed |
| NER | `NlpHust/ner-vietnamese-electra-base` | Warmup completed; it is Vietnamese Electra, not PhoBERT |
| Warmup | Background | `/metrics` can pass before models finish loading |

Startup log sequence: embedding model load, reranker load, NER load, `All models ready`. A prior request in the existing log called Groq and returned HTTP 200 through `/internal/ai/llm-summary`; this is evidence of one successful LLM call, not a full RAG chat evaluation. No inference POST was issued for this audit.

## Retrieval and analytics infrastructure

- RAG graph client connects to the local Compose Neo4j service (`bolt://neo4j:7687`); `/health` reported `neo4j=true`.
- Vector search in `services/ai-rag-core/app/core/retriever.py` calls Neo4j `article_embedding_index`. Index is online, 768-dimensional, and a direct read-only vector-index query returned results.
- PostgreSQL is reached from the RAG container through its configured SQLAlchemy client. `SELECT 1` succeeded and `tech_analytics` returned 1,662 rows.
- Qdrant is a separate optional pipeline. Its 240 article points and zero job points are not the corpus currently queried by RAG.
- ML clustering is configured for report enrichment, but its artifact store is empty and `/health` returns 503. Source `report_service.py` catches clustering lookup errors, so reports can be produced without cluster labels.
- Redis is reachable as a service but has zero keys at the observation time.

## API surface

`GET /openapi.json` advertised:

- GET: `/health`, `/embed/status`, `/chat/session/{session_id}/messages`
- POST: `/agent`, `/career`, `/chat`, `/chat/stream`, `/company-insight`, `/embed/trigger`, `/forecast`, `/internal/ai/llm-summary`, `/internal/ai/moderation-suggestion`, `/interview`, `/recommend`, `/report`, `/summarize`

Only health/status/metrics and OpenAPI GETs were used. Chat history was not fetched. No POST was used to avoid inference, background jobs, or writes.

## Limits of verification

Not verified: natural-language entity extraction output, query strategy decisions, complete GraphRAG chat trace, reranker scores on real candidates, answer grounding/citations, or sustained Groq availability. These require an approved controlled inference evaluation and a reviewed test set.

## Evidence

- Runtime configuration fields read without secret values
- RAG startup/access logs (sensitive lines excluded)
- `GET /health`, `/metrics`, `/embed/status`, `/openapi.json`
- `services/ai-rag-core/app/main.py`
- `services/ai-rag-core/app/core/{embedder,reranker,retriever,generator,pipeline}.py`
- `services/ai-rag-core/app/db/{neo4j_client,postgres_client}.py`
- `services/ai-rag-core/app/api/routes_health.py`


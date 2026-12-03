# Runtime update — 2026-12-03

This addendum records the service refresh performed after the initial preflight. It does not replace the original preflight observations or alter historical experiment records.

## Shared LLM configuration

The ignored repository-root `.env` was checked without displaying secret values. It contains:

- `LLM_PROVIDER=openai`
- `LLM_MODEL=gpt-6.2-sol`
- `LLM_API_KEY` present
- `LLM_MAX_OUTPUT_TOKENS=1024`

The shared provider/model/key/token limit is passed by Compose to `ai-rag-core`, `ml-clustering`, and `data-platform`. Their settings loaders also resolve the repository-root `.env` for local execution. Service-level fallback model defaults were aligned to `gpt-6.2-sol`.

The credential previously pasted into the conversation is treated as exposed. Although a key is present in `.env`, its rotation status cannot be established from presence alone. No external LLM request was sent and no pilot result was produced in this refresh.

## Image and runtime state

On 2026-12-03, Docker images for `ai-rag-core`, `ml-clustering`, and `data-platform` built successfully from the current working tree. Only `ai-rag-core` was recreated. `GET /health` returned `status=ok` and `neo4j=true`; its container health was `healthy`.

The recreated RAG container reported provider `openai`, model `gpt-6.2-sol`, a present key, and a 1,024-token shared output limit. These are configuration and service-health observations only; provider authentication, model access, quota, and generation behavior remain unverified.

Postgres, Neo4j, and Redis remained running. `data-platform`, `ml-clustering`, crawler, scheduler, ingestion, RAGAS, benchmark, and clustering jobs were not started. The orphan container `techradar-rag-research` was observed stopped and left untouched. Free host RAM was approximately 0.89 GiB after RAG startup.

## Evidence classification

| Claim | Status | Evidence |
|---|---|---|
| Shared LLM settings present in root `.env` | `RUNTIME_VERIFIED` | Redacted host settings check |
| Shared settings passed to RAG container | `RUNTIME_VERIFIED` | Redacted container environment check |
| RAG image reflects current source | `ARTIFACT_VERIFIED` | Successful Docker build and recreate |
| RAG health and Neo4j connectivity | `RUNTIME_VERIFIED` | Container health and `/health` response |
| OpenAI key authentication/model availability/quota | `NOT_RUN` | No provider request sent |
| New OpenAI development pilot | `NOT_RUN` | Awaiting a rotated credential |
| Full held-out benchmark and RAGAS | `BLOCKED` | Awaiting reviewed ground truth, pilot evidence, and user budget approval |


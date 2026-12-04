# Live Groq pilot status

**Status: smoke succeeded; pilot generation blocked by incomplete account quota values.**

One authenticated non-generation model metadata lookup returned HTTP 200 and `active=true`. The single smoke generation returned non-empty content, finish reason `stop`, 83 input tokens, 25 output tokens, and 7 reasoning tokens. API cost is $0, no pilot generation rows completed, and all 36 planned rows remain unrun.

The fresh PostgreSQL/Neo4j component fingerprint matches Pilot V2 and Checkpoint 3. No crawler or ETL container/process was detected during preflight. The corpus remains `FINGERPRINTED_NOT_FROZEN`; the checksums do not restore its contents.

No quality, coverage, abstention, retrieval, latency, or token metrics were computed because no pilot samples exist. The six-question pilot is too small for broad scientific quality claims even after it is run. SQL-01 remains unchanged; the current prompt builder keeps only the latest analytics month and therefore drops July from the two-month context.

The project owner approved all six revision 2 rubrics for this bounded pilot on 2026-12-04; all six rows are marked `HUMAN_REVIEWED`. The owner also confirmed Groq Free Plan and revocation of the previously exposed credentials. The local `.env` selects `groq` with `openai/gpt-oss-120b`; its non-empty shared `LLM_API_KEY` differs from the previously exposed credentials, and its value was not displayed or exported. The smoke supplied RPD=1,000 and TPM=8,000 plus current remaining-request/token-window headers. The owner supplied 30 RPM and 200,000 TPD as reference values only, requiring account verification; actual RPM, TPD, and remaining TPD remain unknown and are not assumed. The runner remains gated on those account-effective values.

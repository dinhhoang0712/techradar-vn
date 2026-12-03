# Blockers remaining

1. **Human ground-truth review:** all six samples are machine-verified drafts only. No human approval exists.
2. **Groq account state:** actual Free Plan, account-specific RPM/RPD/TPM/TPD, remaining quotas, reset values, and zero-cost status are UNKNOWN. `RATE-LIMIT-CONFIG.json` has null account values, `api_calls_enabled=false`, and `pilot_approved=false`; the runner must reject execution.
3. **Corpus recoverability:** checksums fingerprint current data but cannot restore it. PostgreSQL and Neo4j fingerprints are not cross-store atomic. Any data change requires new fingerprints and experiment ID.
4. **Source truth/provenance:** internal content and job records were checked, but external source authenticity was not independently validated. Job-company relationship provenance is endpoint/sync-code based; edges have no properties.
5. **SEM-01 sampling:** only two body records ground the draft answer; the excluded demo record and overall corpus coverage warrant reviewer judgment.
6. **COM-01 answer pool:** three verified positive examples are not an exhaustive company set. Use the non-exhaustive precision@3 rubric; do not claim recall.
7. **LLM live parameter support:** `reasoning_effort=low` and `max_completion_tokens=1024` are configured, but no provider request was allowed to confirm parameter support or non-empty generation.
8. **Current runner artifacts:** no pilot rows/results exist. The previous interrupted Groq and failed OpenAI runs remain separate and unchanged.

Do not start the 36-row pilot until a reviewer approves ground truth, the operator manually verifies the Groq Free Plan Limits page and records sanitized values locally, and the pilot is explicitly approved with a confirmed $0 spend ceiling.

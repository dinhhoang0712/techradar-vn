# Blockers remaining

1. **Ground truth:** all 60 candidates remain DRAFT. Development evidence is insufficient to freeze the full answer/evidence key, especially canonical companies, graph provenance, six-month analytics, and the unanswerable set. No human sign-off exists.
2. **Free Plan quota:** the public model-specific quota is not an account-specific observation. Account plan, organization limits, remaining requests/tokens, and reset time are unknown. Runner is explicitly disabled.
3. **Runner correctness:** existing `run_rag_pilot.py` can mark an empty answer `SUCCESS`, hard-codes `expected_answer` as null and manifest ground truth as `HUMAN_REVIEWED`, allows OpenAI, has no durable resume/checksum contract, and does not capture rate headers/reasoning/finish reason.
4. **Model behavior:** historical Groq smoke returned HTTP success with empty message content. No evidence establishes that `reasoning_effort=low` or a 1,024 token cap fixes this. Do not call empty output success.
5. **Software validation:** runner remediation tests, RAG tests, Java backend tests, and Ruff have not been run during this checkpoint. The prior blockers remain.
6. **Corpus freeze:** previous label `2026-12-03-1135` is insufficient as a frozen corpus identity. Current runtime server clock is 2026-12-03T17:26:15Z, while local checkpoint date is 2026-12-04. Full manifest/checksums were not generated.
7. **Clustering:** no research snapshot or historical exact inclusion rule exists; 214 raw technology IDs without membership remain unexplained. No grid search or fitting.
8. **Artifact integration:** checkpoint artifacts are currently local and uncommitted. Existing worktree has unrelated dirty changes; avoid broad staging or commits that include them.

Do not run the pilot or held-out benchmark until items 1–4 are resolved and a separate approval is recorded. The user’s $0 constraint is permanent for this task; a paid pilot is out of scope.

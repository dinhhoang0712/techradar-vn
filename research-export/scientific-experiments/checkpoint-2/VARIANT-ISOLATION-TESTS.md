# Variant isolation test plan

**Not executed.** These tests must run only against isolated mocks/fixtures and must never invoke provider APIs or production databases.

1. **A — vector only:** assert vector called, graph/SQL/expansion/rerank branches match declared A configuration; no hidden adaptive branch.
2. **B — graph only:** assert graph called and vector/SQL remain disabled for the complete pipeline path.
3. **C — fixed legacy baseline:** assert exactly the documented fixed branches. If its legacy behavior differs structurally from D–F, report it as a separate pipeline baseline.
4. **D/E/F:** assert the declared selector, expansion, and unified rerank differences only; selector cannot introduce undeclared branches.
5. **Empty provider response:** HTTP 200 with `content=""` and nonzero/zero usage yields `EMPTY_OUTPUT`, never `SUCCESS` or `GENERATED`.
6. **Abstention:** exact configured abstention phrase yields `ABSTAINED`, separate from empty.
7. **Auth and quota:** synthetic 401/403/429 and `Retry-After` checkpoint and halt without retry, key rotation, provider fallback, or next-row execution.
8. **Partial persistence:** interruption after one completed row leaves valid JSONL and run state; restart skips only checksum-valid terminal rows and continues pending rows.
9. **Context/evidence capture:** saved prompt-context fingerprint, evidence IDs, branch selection and branch results correspond to precisely the mocked inputs; raw PII is redacted.
10. **Ground truth:** answer, answerability, evidence IDs, and review status survive input/output roundtrip; no code path invents human review.
11. **Model and cost gate:** non-Groq provider, wrong model, unknown plan, missing quota values, or nonzero cost setting fails before client creation.
12. **Resume integrity:** altered corpus, candidate, prompt, variants, or model hash rejects resume and requires a new run ID.

Acceptance requires all tests to pass in an isolated research environment and artifacts to show zero network calls. No test result is claimed here.

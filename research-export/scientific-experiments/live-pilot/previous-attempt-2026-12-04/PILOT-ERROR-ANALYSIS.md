# Pilot error and stop analysis

No pilot generation started. The one bounded smoke generation succeeded with non-empty output, finish reason `stop`, and token usage recorded in `SMOKE-TEST-RESULT.json`. The separate authenticated model metadata lookup also succeeded.

Preflight blockers:

1. The project owner approved all six revision 2 rubrics for the bounded pilot on 2026-12-04; all six rows are now `HUMAN_REVIEWED`.
2. Local `.env` now selects Groq / `openai/gpt-oss-120b`. Its non-empty shared key differs from the credentials previously pasted into chat; the value was not displayed or exported. The project owner confirmed revocation of the exposed keys.
3. The owner supplied 30 RPM and 200,000 TPD as reference values only; they are not account-verified. The smoke response supplied RPD/TPM and current remaining-request/token headers, but actual RPM, TPD, and remaining TPD remain unknown.
4. The authenticated model metadata lookup returned HTTP 200 with `active=true` for `openai/gpt-oss-120b`; it provided no rate-limit headers.

No retries, provider fallback, or model switching occurred.

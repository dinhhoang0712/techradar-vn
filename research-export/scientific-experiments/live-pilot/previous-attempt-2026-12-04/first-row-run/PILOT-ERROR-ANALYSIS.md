# Pilot error and stop analysis

The pilot completed one row and stopped before the second provider request.

- Completed: `SEM-01` / variant A; response was non-empty and classified
  `ABSTAINED`, with finish reason `stop`.
- The row used 629 prompt tokens and 28 completion tokens (657 total); the
  runner's conservative request estimate was 3,964 tokens.
- The next row was blocked locally because its conservative estimate exceeded
  the provider's 8,000 TPM ceiling. No request for variant B was sent.
- Pilot generation requests: 1. Pilot API cost: $0.
- No HTTP 401/403/429 or other provider error occurred. No retry, fallback,
  model switch, prompt trimming, or variant skip occurred.
- The checkpoint and raw first-row result were persisted. The run is partial;
  35 planned rows remain not run.

The smoke result for this same Groq model/configuration was reused, not repeated.
The Free Plan was confirmed by the project owner. RPD was 1,000 and TPM 8,000;
the first response reported 999 requests and 6,930 TPM tokens remaining.
Account RPM, TPD, and remaining TPD remain unknown. The local RPM ceiling is 1
and local session token budget is 50,000.

The stop is intentional. Continuing would require changing the prompt, token
estimator, or quota assumptions, which could invalidate the experiment. No
further generation request should be attempted without an approved adjustment.

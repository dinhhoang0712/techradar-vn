# Groq Free Tier quota report

## Completed run

- Run: `groq-free-20261204T024558Z-capped`
- Provider/model: Groq Free Tier / `openai/gpt-oss-120b`
- Matrix: 36 completed rows; 35 new requests plus one exact-hash-matched
  reused result from the prior partial run
- API cost: **$0**
- Automatic retries: 0; paid fallback and model switching: disabled
- Concurrency: 1
- Local RPM ceiling: 1
- Local session token budget: 200,000; actual usage: 161,058
- Approved prompt input cap: 6,800; completion cap: 1,024
- Largest request reservation: 7,808 tokens, below the verified 8,000 TPM
  limit
- 36-row preflight session reservation: 193,759 tokens
- Last provider response headers: 965 requests and 5,713 TPM tokens remaining

The account reported RPD 1,000 and TPM 8,000. Account RPM, TPD, and remaining
TPD were unavailable and remain unknown; public free-plan references were not
used as verified account limits. No quota error or HTTP 401/403/429 occurred.
All requests were sequential and approximately one minute apart under the
local RPM gate.

The smallest gap between recorded request-start timestamps was 59.9998
seconds, and no provider rate-limit response occurred. A 100 ms local wait
margin was added after the completed run for future executions; it was not
applied retroactively.

The provider's Free Tier and model-availability/smoke results were reused from
the prior configuration. No smoke request or model-metadata request was
repeated for this run.

Token totals include the reused SEM-01/A response and all 35 new responses:
155,721 prompt, 5,337 completion, 1,025 reasoning, 161,058 total. These
observed totals are not a claim that the unknown account TPD was independently
verified; the local budget remained below its approved ceiling.

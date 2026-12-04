# Groq Free Tier quota report

## Result

The bounded pilot stopped locally after one generation request. The next
request's conservative token estimate exceeded the configured TPM limit of
8,000. The runner submitted no second request and did not retry.

- Plan: Groq Free Tier, confirmed by project owner (2026-12-04)
- Model: `openai/gpt-oss-120b`, authenticated availability preflight returned
  HTTP 200 / `active=true`
- RPD: 1,000; TPM: 8,000 (provider response headers)
- Remaining requests after the pilot request: 999
- Remaining TPM after the pilot request: 6,930
- Account RPM, TPD, and remaining TPD: **unknown**; not inferred from public
  reference values
- Local ceiling: 1 RPM; local session budget: 50,000 tokens
- Automatic retries: 0; paid fallback: disabled; model switching: disabled
- API budget: **$0**
- Model metadata lookup: 1 prior non-generation request, reused
- Smoke test: 1 prior generation request, reused; no new smoke call
- Pilot generation requests: 1; pilot generation cost: **$0**

The successful first row used 629 prompt tokens and 28 completion tokens. Its
conservative reservation was 3,964 tokens. The next prompt did not fit within
the 8,000 TPM cap under the runner's fail-closed estimate. The available
remaining TPM after the first response was 6,930; even after a TPM reset the
next request's estimate exceeded the configured per-minute ceiling.

The project owner's public references of 30 RPM and 200,000 TPD are not
account-verified and were not used as effective quotas. Unknown TPD values
remain null. The pre-existing smoke and model-availability results were reused
for this same provider, model, and configuration.

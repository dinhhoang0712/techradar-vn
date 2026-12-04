# Groq Free Tier quota preflight

One non-generation model lookup and one smoke generation request were made. No pilot rows have been run.

- Free Plan: **CONFIRMED BY PROJECT OWNER (2026-12-04)**
- `openai/gpt-oss-120b` availability for this account: **CONFIRMED ACTIVE (HTTP 200, 2026-12-04)**
- Actual account RPM: **UNKNOWN** (user supplied 30 as a reference only)
- Actual account TPD: **UNKNOWN** (user supplied 200,000 as a reference only)
- Remaining TPD: **UNKNOWN; not assumed to equal 200,000**
- RPD: **1,000** (smoke response header)
- TPM: **8,000** (smoke response header)
- Remaining requests: **999** (smoke response header)
- Remaining tokens in current TPM window: **7,401** (smoke response header)
- Reset headers: requests `1m26.4s`; tokens `4.492s`; `Retry-After`: **not returned**
- Configured API budget ceiling: **$0**
- Requests made: **2 total** (1 model lookup, 1 generation smoke; 0 pilot generations)

Groq publicly lists `openai/gpt-oss-120b` as a supported model. The public rate-limit table labels its published limits as Developer Plan base limits, so those values are not used for this Free Tier pilot. The account's Limits page is the required source for its effective Free Plan limits and remaining quota. Sources checked 2026-12-04: Groq Docs, “Rate Limits” and “Supported Models.”

The project owner confirmed the Groq Free Plan and revocation of the previously exposed keys. The authenticated model lookup confirmed `openai/gpt-oss-120b` is active; it returned no rate-limit headers. The single smoke generation succeeded with finish reason `stop`, 83 prompt tokens, 25 completion tokens, and 7 reasoning tokens. Its response supplied RPD, TPM, remaining requests/tokens in the current TPM window, and reset headers. The owner supplied 30 RPM and 200,000 TPD as reference values that still require account verification. Actual RPM, TPD, and remaining daily tokens remain unknown; the quota guard does not assume them, so it does not authorize the 36 pilot generations yet. The ignored local `.env` names provider `groq` and model `openai/gpt-oss-120b`; the non-empty shared key value was not displayed or exported and differs from the credentials previously pasted into chat.

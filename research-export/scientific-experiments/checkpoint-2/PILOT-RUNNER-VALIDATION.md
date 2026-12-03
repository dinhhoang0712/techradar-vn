# EXP-03 pilot runner validation

**Result: FAIL / NOT ELIGIBLE TO RUN.** Inspection only; no runner execution or API request.

| Requirement | Current code finding | State |
|---|---|---|
| Groq Free Plan only | Accepts `openai` or `groq`; model comes from shared settings | FAIL |
| Exact model availability check | No model check; no call made to verify account enablement | UNKNOWN |
| Cost cap $0 | Does not establish plan/billing state or hard no-charge condition | FAIL |
| Sequential execution | Nested loops issue one row at a time | PASS by inspection |
| Empty output handling | `status = "SUCCESS"` even if `generated` is empty | FAIL |
| Finish/reasoning metadata | Not captured | FAIL |
| Token cap | Fixed 256; no evidence it caused historical empty outputs | PARTIAL |
| Expected answer retention | Writes `expected_answer: None` regardless of dataset | FAIL |
| Ground-truth status | Manifest hard-codes `HUMAN_REVIEWED` | FAIL |
| Checkpoint/resume | JSONL flush exists, but no run-state resume/dedup/checksum validation | FAIL |
| Rate limits | No quota preflight, response header capture, Retry-After handling, or circuit breaker | FAIL |
| Variant isolation | A/B/C behavior has selector hooks but needs isolated mocked call assertions; no tests executed | NOT VALIDATED |
| Context capture | Stores counts/IDs only; not the exact sanitized prompt context | FAIL |
| Branch accounting | Tracks some executed calls; missing consistent selected/successful/non-empty accounting | PARTIAL |
| Provider separation | Output filenames are provider-specific, historical runs are separate | PARTIAL |

## Historical empty-output investigation

The archived run reports 10 empty `generated_answer` values out of 20 pilot rows. A historical one-request smoke reported HTTP success, 78 input tokens and 8 completion tokens, with empty message content. The inspected runner records prompt/completion usage but drops `finish_reason`, reasoning usage/details, request/response metadata and raw content state. These records do not establish why output was empty.

No causal claim is made about the 256 token cap. A future isolated remediation may compare `reasoning_effort=low` and a 1,024 completion cap only after checking GPT-OSS parameter support and only within the same model/variant experiment; if parameters differ, identify the runs separately. This checkpoint made no request.

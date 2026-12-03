# EXP-03 run artifacts

The historical Groq run artifact is the interrupted pilot archive:

- `pilot-results-groq-interrupted.jsonl`
- `pilot-run-manifest-groq-interrupted.json`

It contains 20 of 36 planned rows and is operational evidence only. Do not combine it with a future OpenAI run.

The separate OpenAI attempt is recorded in `pilot-results.jsonl`: 20 of 36 planned rows, 19 provider quota errors, one abstaining response, and no token usage metadata. Keep it separate from both the historical Groq run and any future Groq retry.

`run_rag_pilot.py` now accepts the shared `openai` or `groq` provider setting and writes timestamped, provider-specific result and manifest files. Before it sends requests, it requires one `HUMAN_REVIEWED` development question in each of the six categories. All current candidates are DRAFT, so a new pilot is not yet eligible. The Groq key pasted into chat is exposed; rotate it, then place the replacement in the ignored root `.env` before a run. No result rows are fabricated to fill these gaps.

On 2026-12-04, the first Groq authentication smoke request returned HTTP 401. A second one-request smoke using the alternate credential returned HTTP success with model `openai/gpt-oss-120b` and reported 78 input / 8 output tokens, but its message content was empty. This confirms the endpoint accepted the credential; it does not validate usable answer generation. Neither request ran RAG retrieval or created a pilot row. Credentials were not written to `.env`.


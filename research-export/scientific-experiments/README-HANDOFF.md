# ChatGPT handoff

This folder contains the experiment evidence and a final report for review. Start with:

1. `FINAL-EXPERIMENT-REPORT.md`
2. `MISSING-OR-BLOCKED.md`
3. `EXPERIMENT-LIMITATIONS.md`
4. `EXP-02/ground_truth_review.md`
5. `EXP-03/experiment-plan.md` and `EXP-03/estimated-api-cost.md`

The configured app provider is OpenAI API, not ChatGPT Plus chat usage. The model is `gpt-6.2-sol`. ChatGPT Plus and API Platform are separate products; the app uses a project API key and API project billing. ChatGPT Plus does not include the API credit benefit; OpenAI currently lists it for eligible Pro and Business subscriptions. The credential pasted into the conversation is considered compromised. Revoke it and replace the ignored root `.env` value before any API request.

The RAG service images have been refreshed and RAG is healthy. A separate OpenAI attempt was later recorded in `EXP-03/pilot-results.jsonl` (20/36 rows: 19 quota errors, one abstention, no token usage). The historical Groq pilot remains partial and separate. On 2026-12-04, the first Groq authentication smoke returned HTTP 401; a second returned HTTP success with 78 input / 8 output tokens but empty message content. Neither ran RAG or created pilot rows. The runner is prepared for a new Groq pilot, but requires a rotated credential and one `HUMAN_REVIEWED` development question per category. The draft benchmark needs human evidence review before quality scoring. The full held-out run, large RAGAS run, and broad clustering search remain behind the master prompt's approval checkpoint.

This package contains no `.env` file or secret value. It contains draft research questions and anonymized/structural research artifacts; review them before external sharing.


# Live Pilot V2 report

**Status: completed — 36/36 question/variant rows.**

## Run

- Run ID: `groq-free-20261204T024558Z-capped`
- Corpus: `rag-corpus-2026-12-04-2006995e35e7ea9c`
- Provider/model: Groq Free Tier / `openai/gpt-oss-120b`
- Matrix: six questions × six unchanged variants (A–F)
- Results: 17 `GENERATED`, 19 `ABSTAINED`; no empty outputs or provider errors
- Requests: 35 new generation requests in this run; SEM-01/A was reused only
  after its prompt SHA-256 exactly matched the current prompt. The matrix
  therefore contains 36 provider-generated observations across the prior and
  current runs, without exceeding the 36-request maximum.
- Smoke test: prior result reused; zero new smoke requests
- API cost: **$0**
- Automatic retries: 0; paid fallback and model switching: disabled

## Token budget and context policy

The approved pilot-only protocol capped estimated prompt input at 6,800 tokens,
preserving the system prompt, question, and instructions while removing only
the lowest-priority tail evidence. The 36-row read-only preflight estimated
193,759 session tokens, within the approved 200,000-token local budget. The
largest request reservation was 7,808 tokens, below the verified 8,000 TPM
limit. Actual usage was 161,058 tokens: 155,721 prompt, 5,337 completion, and
1,025 reasoning tokens.

Five prompts required context trimming: TEC-01/B, TEC-01/C, TEC-01/D, TEC-01/E,
and UNA-01/E. The runner removed 137 lower-priority graph-expansion triples and
32 lower-priority graph jobs in total. Each row records the dropped record
identifiers and hashes, retained evidence IDs, and before/after token estimates
in `RAW-PILOT-RESULTS.jsonl`.

The local RPM ceiling was 1, concurrency was 1, and all 35 new calls were
sequenced approximately one minute apart. The final provider response reported
965 requests and 5,713 TPM tokens remaining. Account TPD and remaining TPD were
not available and remain unknown; no public quota reference was treated as an
account limit.

The minimum spacing between recorded request-start timestamps was 59.9998
seconds; no provider rate-limit response occurred. After this run, a 100 ms
wait margin was added to the local limiter for future executions. That
post-run hardening did not alter or rerun these results.

## Corpus and ground truth

The runtime fingerprint was checked before the run, after every new generation
row, and after completion. All 37 checks matched corpus
`2006995e35e7ea9c674fe44e93d62b36c9604bf08e9bd66ec8e79e76e6cfbdd2` and vector
index metadata checksum
`82196351f1675b33991ba6345815d338054a9ff477e2553bab6f88b386a96a41`. An
independent post-run fingerprint matched as well. PostgreSQL writer checks
reported zero before and after the pilot; no crawler, ETL, or scheduler
container was running. No database writes or database snapshot exports
occurred.

All six Revision 2 ground truths remained unchanged on the new corpus. Their
existing approval was preserved; no new `HUMAN_REVIEWED` decision was created.

## Interpretation and limits

This pilot records live generation outcomes, not human quality scores. The
17 generated answers have not been scored, and the 19 abstentions do not by
themselves establish answer quality. Context trimming is recorded per row and
is part of this approved pilot protocol. The reused SEM-01/A latency came from
the earlier partial run; latency summaries identify reused versus new samples
and should not be read as production parallel-pipeline measurements.

No full benchmark, RAGAS run, crawler, ETL, or retraining was performed. The
corpus manifest contains checksums, not a restorable database snapshot.

See `RAW-PILOT-RESULTS.jsonl`, `LIVE-PILOT-MANIFEST.json`,
`PILOT-SUMMARY.csv`, `PER-QUESTION-REVIEW.csv`, `TOKEN-USAGE-SUMMARY.json`,
`TOKEN-BUDGET-PREFLIGHT-capped.json`, `CORPUS-CHANGE-ANALYSIS.md`,
`NEW-CORPUS-MANIFEST.json`, and `CORPUS-VERIFICATION.json`. The original
one-row run and its reports are preserved under
`previous-attempt-2026-12-04/first-row-run/`.

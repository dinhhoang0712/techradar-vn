# Live Pilot V2 report

**Status: partial; stopped by the local TPM safety gate.**

## Run

- Run ID: `groq-free-20261204T020048Z`
- Corpus: `rag-corpus-2026-12-04-2006995e35e7ea9c`
- Provider/model: Groq Free Tier / `openai/gpt-oss-120b`
- Planned: 6 questions × 6 variants (A–F), at most 36 generation requests
- Completed: 1 row (`SEM-01`, variant A); 35 rows not run
- Result: one non-empty response, classified `ABSTAINED`; no human answer score was recorded
- Pilot API requests: 1; API cost: **$0**
- Smoke test: prior successful smoke result reused; no smoke request repeated
- Automatic retries, paid fallback, and model switching: 0 / disabled / disabled

The runner stopped before submitting the next request (`SEM-01`, variant B):
its conservative prompt-token estimate exceeded the configured 8,000 TPM
ceiling. This is a local quota stop, not a provider error. The runner did not
lower the estimate, trim the prompt, skip a variant, or retry. Those changes
would alter the approved experiment. Account TPD and remaining TPD remain
unknown and are not fabricated.

## Corpus and ground truth

The original checksum discrepancy was caused by PostgreSQL COPY text-vs-CSV
serialization. Recomputing the checkpoint's original algorithm against current
runtime rows reproduces every historical component checksum. The current
canonical row-JSON method matches the runner runtime fingerprint. All six
revision-2 questions, answerability labels, entities, graph relationships, and
analytics values revalidated unchanged. Their prior human approval is retained;
no new `HUMAN_REVIEWED` decision was created.

The fingerprint matched before the run and after the quota stop. No crawler,
ETL, or scheduler writer was detected, and no database writes occurred. The
corpus is fingerprinted but not restorable; no database dump was produced.

## Interpretation and limits

This is one partial observation, not a completed comparison of variants.
Quality, retrieval, coverage, latency, and cross-variant metrics are not
reported. The one abstention on an answerable question is not a quality
estimate. No full benchmark, RAGAS run, crawler, ETL, or retraining was run.

See `RAW-PILOT-RESULTS.jsonl`, `LIVE-PILOT-MANIFEST.json`,
`PILOT-SUMMARY.csv`, `PER-QUESTION-REVIEW.csv`, `CORPUS-CHANGE-ANALYSIS.md`,
`NEW-CORPUS-MANIFEST.json`, and `CORPUS-VERIFICATION.json`. Earlier preflight
artifacts are retained under `previous-attempt-2026-12-04/`.

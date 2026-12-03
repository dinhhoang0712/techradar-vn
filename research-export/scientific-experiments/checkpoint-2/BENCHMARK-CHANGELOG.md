# Benchmark changelog

## Checkpoint 2 — 2026-12-04

- Preserved 60 questions, six categories, 12 development and 48 held-out samples, six variants, and one primary repeat.
- Prepared a separate 12-row development review view. Source baseline files under `EXP-02/` were not overwritten.
- In the development review copy, clarified `TEC-02` to require both Kafka **and** Spark on the same Data Engineer job.
- Proposed a `COM-01` scope that reports distinct canonical companies only when a stable company ID is available. The current PostgreSQL processed-jobs table exposes `company_name`, not a canonical company ID, so the original question is retained and expected company counts remain unresolved.
- Added `CANDIDATE-REVISION-REGISTER.md` with wording proposals for every ID named by the Checkpoint 1 review. The original EXP-02 benchmark and split files remain unchanged as baseline; proposals with placeholders or unverified assumptions are not frozen into scored data.
- No sample was moved across the split; no question was removed; no expected answer was asserted as human-approved.
- Changed the cost policy from the older proposed $1 maximum to the higher-priority $0 API-spend ceiling. No API call was made.
- No results from Groq, OpenAI, or other providers were merged. Historical pilot artifacts are unchanged.

## Pending review

All candidate answers and evidence relevance judgments require reviewer validation. Candidate wording changes do not constitute ground-truth approval.

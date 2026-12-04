# Error analysis

- 36 rows; runner labels: 17 `GENERATED`, 19 `ABSTAINED`.
- Empty answers: 0; provider/error rows: 0; completion-truncated rows: 0.
- Runner labels are not treated as accuracy. False refusals occur on answerable
  questions; four UNA-01 rows labeled `GENERATED` still semantically refuse to
  make an unsupported future-hiring claim.
- Main failure classes: article retrieval/reranking eliminated article
  context; evidence IDs were not propagated; analytics formatting dropped the
  historical July row; job alternatives were overstated as individually
  mandatory; and one answer conflated company and job locations.
- No provider errors, automatic retries, paid fallback, empty responses, or
  completion truncation occurred in the saved pilot. No live generation was
  rerun for this evaluation.

See [SEMANTIC-ABSTENTION-ANALYSIS.csv](./SEMANTIC-ABSTENTION-ANALYSIS.csv) for
per-answer semantics and [RETRIEVAL-DIAGNOSTICS.csv](./RETRIEVAL-DIAGNOSTICS.csv)
for separate offline replay evidence.

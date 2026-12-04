# Latency analysis

## Observed timings

All 36 observations use sequential research-orchestrator timings, not
production parallel-pipeline measurements:

| Metric | Min | Median | Mean | Max |
|---|---:|---:|---:|---:|
| End-to-end sequential | 2.161 s | 50.648 s | 48.881 s | 52.406 s |
| Recorded retrieval stage | 0.094 s | 2.264 s | 5.900 s | 50.014 s |
| Generation stage | 0.465 s | 1.303 s | 1.382 s | 3.194 s |

The raw data also retains stage-level timings. Provider request starts are
roughly one minute apart for new calls; the run manifest reports 35 new
requests and one reused response. The end-to-end clock includes the local RPM
gate, but a separate exact limiter-wait duration is not recorded. Therefore no
exact quota-wait estimate is subtracted; stage residuals also contain
orchestration/checkpoint work. The seeded row has its original request
timestamp and must not be used to calculate current-run inter-request spacing.

The high retrieval-time tail is consistent with CPU reranking: raw timings
include rerank-heavy rows such as SEM-01/A and TEC-01/F. Offline replay logits
are not historical original-run logits. Generation durations are materially
shorter than end-to-end sequential durations.

## Interpretation

Do not interpret these sequential timings as production parallel latency. Six
questions, six variants, one sequential run, and quota waits make this
unsuitable for generalized performance claims. See
[VARIANT-COMPARISON.csv](./VARIANT-COMPARISON.csv) for descriptive per-variant
latency/token summaries.

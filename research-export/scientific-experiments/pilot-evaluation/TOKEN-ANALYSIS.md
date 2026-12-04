# Token analysis

Provider-reported usage across 36 observations:

- Prompt: **155,721**
- Completion: **5,337**
- Reasoning: **1,025**
- Total: **161,058**
- Median total per observation: **5,148** (range **657–6,910**)

This includes one previously generated response reused after exact
prompt-hash validation; the manifest records 35 new requests.

Five prompts were trimmed to the approved 6,800-token prompt-input cap:
TEC-01/B, C, D, E and UNA-01/E. The removed tail comprised 137 graph expansion
triples and 32 graph jobs in aggregate. The runner preserved system
instructions and the question. No completion was truncated; no output was
empty.

Token totals are descriptive measurements for this specific six-question
matrix. They do not predict production throughput, concurrent billing, or
average workload cost. The live run's API cost remains **$0**; this evaluation
made no API requests.

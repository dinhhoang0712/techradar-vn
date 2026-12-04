# Pilot outcome analysis

The live pilot completed all 36 question/variant rows. There were 17
`GENERATED` responses and 19 `ABSTAINED` responses; no row was empty and no
provider or quota error occurred. The runner used zero automatic retries,
no paid fallback, and no model switch.

SEM-01/A was not regenerated. Its prior Groq Free Tier result was reused only
after the current prompt SHA-256 matched exactly. The new run therefore sent
35 generation requests and produced a complete 36-row matrix without
exceeding the experiment's 36-request maximum.

Five prompts were reduced to the approved 6,800-token input cap by trimming
lower-priority context only: TEC-01/B, TEC-01/C, TEC-01/D, TEC-01/E, and
UNA-01/E. In total, 137 graph-expansion triples and 32 graph jobs were
removed. The question, system prompt, and instructions were preserved; each
row records the specific removed-record references and hashes.

The response labels are not correctness judgments. No generated answer was
human-scored, and no new `HUMAN_REVIEWED` decision was created. See the raw
rows for variant-level answers, evidence IDs, token usage, and truncation
details.

The previous quota stop was not repeated: preflight validated the revised
budget and exact seed hash before any new generation request. The prior smoke
result was reused, with no new smoke call.

# Offline evaluation of Live Pilot V2

## Executive summary

The saved pilot contains **36/36** observations: 35 new Groq Free Tier
requests plus one exact-prompt-hash reuse, with recorded API cost **$0**. This
evaluation only inspected saved outputs and ran local/offline retrieval
diagnostics. No Groq/LLM API call, benchmark, RAGAS, crawler, ETL, retraining,
production write, or production source-code change was made.

Assessments are AI-assisted and are not human scores. No values are marked
`HUMAN_REVIEWED`; the separate human scoring sheet is blank. Original
`GENERATED`/`ABSTAINED` labels and raw results remain untouched.

| Rubric-specific result | Count |
|---|---:|
| Correct answer | 3 |
| Partial answer | 15 |
| Incorrect answer | 1 |
| False abstention on an answerable question | 11 |
| Correct refusal on UNA-01 | 6 |

These are descriptive researcher assessments of this 36-row pilot, not
population-level accuracy estimates. The semantic audit identifies nine
additional partial/contradictory refusal components (SEM-01/B–F and SQL-01/C–F)
inside answers classified as partial or incorrect. Thus 20 of 30 answerable
observations contain some false-refusal component; this is separate from the
11 full false abstentions above.

## Method and evidence boundary

- Reviewed every line of
  [RAW-PILOT-RESULTS.jsonl](../live-pilot/RAW-PILOT-RESULTS.jsonl) against the
  six approved Revision 2 rubrics in
  [PILOT-GROUND-TRUTH-REVISION.jsonl](../pilot-v2/PILOT-GROUND-TRUTH-REVISION.jsonl).
  Ground truth was previously revalidated on corpus fingerprint
  `2006995e35e7ea9c674fe44e93d62b36c9604bf08e9bd66ec8e79e76e6cfbdd2` with no
  changed questions. A final read-only recomputation after evaluation returned
  the same fingerprint and vector-index checksum
  `82196351f1675b33991ba6345815d338054a9ff477e2553bab6f88b386a96a41`.
- Answer correctness, completeness, prompt support, unsupported claims, false
  or partial abstention, and correct refusal are distinguished in
  [ANSWER-ASSESSMENT.csv](./ANSWER-ASSESSMENT.csv) and
  [SEMANTIC-ABSTENTION-ANALYSIS.csv](./SEMANTIC-ABSTENTION-ANALYSIS.csv).
  Runner status is never used as accuracy.
- The assessment judgment is AI-assisted; source/value checks explicitly
  identified as deterministic are separate from it. Human reviewer and score
  fields remain blank in the separate human sheet.
- Alternative job evidence was matched against captured prompt text and
  cross-checked against read-only database evidence. The supplemental mapping
  is scoped in [EVIDENCE-ID-AUDIT.md](./EVIDENCE-ID-AUDIT.md) and
  [EVIDENCE-MAPPING-RECONSTRUCTION.jsonl](./EVIDENCE-MAPPING-RECONSTRUCTION.jsonl).
- Retrieval/reranking was replayed offline with cached models on the same
  recorded corpus. Replay logits/counts are **not** historical original-run
  logits. No relevance ranking metrics are computed because reliable complete
  per-row IDs and candidate-level relevance judgments do not exist.

## Findings by question

- **SEM-01:** 0/6 complete answers. B–F discuss job/graph topics or acknowledge
  missing article context; C also incorrectly says Python is absent from
  article topics. Verified article-body evidence exists in the corpus, but no
  article passage was present in the prompt.
- **TEC-01:** A–E are false refusals against the corpus-answerable rubric; B–E
  also had job records in captured context. F attempts a valid alternative
  (Reeracoen) but assigns the company's Hồ Chí Minh location to a posting whose
  title/job location indicates Hà Nội. The rubric accepts a valid alternative;
  it does not require the VNG seed.
- **COM-01:** B, D and E give supported company/job examples. C is partial
  because it assigns the FPT job two cities, conflating company and job
  locations. A and F falsely refuse. The seed examples are not an exhaustive
  set.
- **MUL-01:** B–E identify a same-job Techcom Securities posting and AWS stack
  but overstate Python as individually mandatory although the source lists
  alternatives. F names the Liam job but misreads its “2 of 4 technologies”
  rule and adds unsupported FastAPI. A falsely refuses.
- **SQL-01:** C–F correctly provide December Python values (145 jobs, 0
  articles) but incorrectly say July is absent. The July row (145/44) exists
  in the database; the formatter renders only the latest month. A and B falsely
  refuse.
- **UNA-01:** all six semantically make the correct refusal: no company can be
  named with certainty from this snapshot. Only two were runner-labeled
  `ABSTAINED`; four `GENERATED` rows also refuse the requested future ranking.
  Tangential company examples/advice do not establish future hiring plans.

## Retrieval and data quality

Offline replay retrieved five vector candidates per question. All **30/30**
article candidates scored below the configured raw reranker threshold `0.40`,
leaving zero article passages. Replay scores were negative; the implementation
applies the threshold directly to raw logits without sigmoid. These are replay
values, not original-run logits.

Unified replay retained 0/33 jobs for COM-01, 1/20 for MUL-01, 0/20 for SEM-01,
0/20 for SQL-01, 4/39 for TEC-01, and 0/22 for UNA-01. It retained zero
companies for each question. SQL replay selected one of two SQL rows for
SQL-01; the prompt formatter then emitted the latest month only. See
[RETRIEVAL-DIAGNOSTICS.csv](./RETRIEVAL-DIAGNOSTICS.csv) for per-question data.

Data review found the TEC-01/B JobsGO salary magnitude mismatch, distinct
job/company locations, and overstatement of alternative skill lists. See
[DATA-QUALITY-FINDINGS.md](./DATA-QUALITY-FINDINGS.md). No production record
was changed.

## Performance and tokens

Sequential end-to-end timing median is **50.648 s**; retrieval median is
**2.264 s**; generation median is **1.303 s**. Provider token usage totals
**161,058** across the 36 observations. End-to-end timing includes local RPM
waiting and is not production parallel latency; exact limiter wait is
unavailable. Detailed analyses are in
[LATENCY-ANALYSIS.md](./LATENCY-ANALYSIS.md) and
[TOKEN-ANALYSIS.md](./TOKEN-ANALYSIS.md).

## Conclusions and limitations

This six-question pilot illustrates qualitative failure modes, not a general
model ranking or statistical comparison. Do not compute accuracy from runner
statuses, do not claim Recall@K/MRR/nDCG, and do not generalize sequential
latency to production parallel operation. Human scoring remains pending;
[HUMAN-SCORING-SHEET.csv](./HUMAN-SCORING-SHEET.csv) contains no human values.

Requested plots are in [figures/](./figures/) and can be regenerated with
[plot_pilot_evaluation.py](./plotting-scripts/plot_pilot_evaluation.py).

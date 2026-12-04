# SQL-01 runtime evidence check

Read-only query run against PostgreSQL `techradar` on 2026-12-04. It used a `REPEATABLE READ READ ONLY` transaction.

| Observed at (UTC) | Row ID | Month | Technology | `job_count` | `article_count` |
|---|---:|---|---|---:|---:|
| 2026-12-04 00:00:21.352172+00 | 1637 | 2026-07-01 | Python | 145 | 44 |
| 2026-12-04 00:00:21.352172+00 | 13297 | 2026-12-01 | Python | 145 | 0 |

The fresh component fingerprint matches Checkpoint 3: `c480c37bf2ade518a9e1ac0a5a37e07cf2d7a14939ce90ac20212d0b9a495b61`. These remain stored analytics values, not independently validated market totals.

The current SQL retriever requests a month window, but `prompt_builder._build_analytics_block()` groups by technology and formats only the latest month. The older July row is therefore discarded before generation. The current end-to-end prompt cannot answer this two-month comparison. This limitation applies to the shared prompt builder and was not bypassed for any variant.

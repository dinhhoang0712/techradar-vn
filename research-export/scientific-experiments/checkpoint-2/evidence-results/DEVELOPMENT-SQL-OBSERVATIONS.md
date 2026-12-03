# Development SQL observations

Database queried: `techradar` PostgreSQL. Queries executed inside explicit read-only transactions on 2026-12-04 local checkpoint (database server clock reports `2026-12-03T17:26:15Z`; individual statements are in `evidence-queries/`). No rows containing contact details, salaries, descriptions, URLs, or database dumps were exported.

| Candidate | Captured observation | Evidence interpretation |
|---|---|---|
| SEM-01 | Article records tagged with Python include IDs `4946c0ba092e503d4e3de89dad6fb795`, `dff036760baf3610ef32d6c5b723c5b2`, and `e8b4feeb80b4d584e1226f84b5114a48`; titles concern DevOps, AI/Data Science, and AI in Vietnam. | Supports a draft corpus-scoped answer theme, but article title/entity tags alone do not justify a complete expected answer. Full source evidence and relevance review remain outstanding. |
| TEC-01 | One processed job row matched the exact `technologies @> ['Python']` query: job ID `177c7d82d746926a226d725e78efef5a`, title “AI Engineer (Python/RAG)”. | A concrete positive example exists. Query is not a completeness proof if technology arrays are inconsistent; reviewer should inspect extraction rule and source record before approval. |
| COM-01 | At `2026-12-03T17:32:35.140079Z`, 390 processed job rows and 187 distinct company-name strings matched “Hà Nội”. | Names are not canonical company IDs; the result cannot serve as a unique-company count. Keep expected answer unset pending entity resolution and scope review. |
| MUL-01 | At `2026-12-03T17:32:35.140079Z`, analytics returned Python and Java rows for July and December 2026 only: Python 145/145, Java 92/92 `job_count` for July/December; article counts were Python 44/0 and Java 11/0. | The intervening months are absent and lineage is unknown; current aggregates cannot ground the requested comparison or related technologies. Keep expected answer unset. |
| SQL-01 | Python analytics rows in the queried July–December window: July `job_count=145, article_count=44`; December `job_count=145, article_count=0`. August–November Python rows were absent from the captured query. | Not a complete six-month series; absence of rows is not evidence of zero. Do not calculate a six-month trend or treat this as market demand. |
| UNA-01 | At `2026-12-03T17:32:35.140079Z`, the schema query returned no public table name containing “forecast”. | This does not prove the entire system has no forecasting source. The certainty/future horizon is unsupported by this database view; retain as a draft abstention candidate, subject to reviewer confirmation. |

Rows above are machine-captured observations only. None is approved ground truth. IDs are evidence pointers, not proof that the associated records are relevant or accurate.

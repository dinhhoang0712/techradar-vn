# EXP-06 monthly analytics lineage audit

**Observation:** `2026-12-03T23:42:54+07:00`. PostgreSQL queries used `BEGIN TRANSACTION READ ONLY`; Neo4j sessions were read-only. No row text, title, URL, credential, or personal record was exported.

## What the stored analytics table contains

`tech_analytics` stores only `technology_name`, `month`, `job_count`, `article_count`, growth fields, and ranking. It has no Bronze object ID, Silver row ID, source URL, crawl batch, or source-count field. Therefore its August–December aggregates cannot be traced row by row from the table itself.

The monthly values were re-queried and the CSV headers corrected to match the actual SQL columns:

| Month | Rows | Sum job_count | Sum article_count | Rows with zero job_count |
|---|---:|---:|---:|---:|
| 2026-08 | 17 | 0 | 41 | 17 |
| 2026-09 | 16 | 0 | 45 | 16 |
| 2026-10 | 15 | 0 | 39 | 15 |
| 2026-11 | 14 | 0 | 31 | 14 |
| 2026-12 | 392 | 4,045 | 0 | 0 |

Earlier CSV headers incorrectly called the third and fifth query outputs `technology_rows` and `source_count_sum`. Those values were the job-count sum and the number of zero-job rows; `analytics-monthly-coverage.csv` now uses the correct names.

## Bronze and Silver evidence

- `dp_bronze_catalog` has 5,208 records, all crawled between June 29 and July 24, 2026; no Bronze catalog rows are dated August–December.
- Of 4,266 Silver article rows, 4,264 match a Bronze catalog row by ID or source URL. The `bronze_path` field is null on all 4,266 article rows, so the URL/ID join is the available linkage.
- Of 947 Silver job rows, 944 match Bronze by ID or source URL. Silver job records have no publication-date column. Their `processed_at` values range from June 29 to July 24, 2026.
- These joins establish broad source linkage for the current Silver records. They do not identify which Silver/Graph records contributed to each stored technology-month aggregate.

## Why zero and December values are not market counts

The Gold ETL's dated job query uses `posted_date`, `due_date`, or `created_at` from Neo4j Job nodes. Current runtime has 860 Job nodes and zero values for all three properties, so that query cannot assign historical posting months. The ETL separately places current per-technology Job snapshot counts into the current month. That explains the shape of December's 4,045 aggregate as a current-graph snapshot sum; it is not evidence of 4,045 jobs posted in December.

Current Neo4j Article-month totals do not match the stored article aggregates in any of the five observed months: August is 39 mention edges versus stored 41; September 39 versus 45; October 37 versus 39; November 27 versus 31; December 30 versus stored 0. These totals count different things (current graph mention edges versus stored technology-month aggregate values) and come from non-atomic snapshots. The comparison is a discrepancy signal, not a row-level reconciliation.

**Conclusion:** provenance for August–December `tech_analytics` rows remains **UNKNOWN**. Do not infer zero labor demand or attribute the aggregates to Bronze/Silver source rows without restoring dated source fields and a row-level lineage key or reproducible aggregation snapshot.

# Corpus checksum discrepancy analysis

## Finding

The PostgreSQL `articles` and `jobs` checksums changed because the fingerprint
serializer changed, not because the runtime rows changed. Recomputing the
checkpoint-3 fingerprint with its original PostgreSQL `COPY` text-mode reader
matches all nine historical component checksums, including the complete
`dp_processed_articles` and `dp_processed_jobs` row projections. The newer
fingerprint implementation uses `COPY ... FORMAT CSV` and a CSV parser, which
normalizes PostgreSQL COPY escaping before hashing each `to_jsonb(row)::text`
value. The RAG runner hashes the same JSON text directly through SQLAlchemy.
The new fingerprint utility and runner therefore agree with each other, while
the old and new transport encodings produce different article/job hashes.

| Component | Rows | Checkpoint/original method | Current canonical method |
|---|---:|---|---|
| PostgreSQL articles | 4,266 | `bd7e614a0be21bbe21db1e73db99c3b443ffa0b5af808f31b8b3ed909006930e` | `60c6bcdc1644ffc9ada250d7cff990634525d8ae8cecec79545aca4f87207b9b` |
| PostgreSQL jobs | 947 | `caa85e9d20e227b083f13a607c9a826e657425c6c6ebdcccdb078c55268838b1` | `a173d679ccf082c26eedd9d515235a946372422babc5c1d25ece79c1d91ba7d5` |
| PostgreSQL analytics | 2,039 | `9182db36f6a57d218ac9752d5b966e898416dbf3d796eb74d2a587beb6a11f28` | unchanged |

The original method was re-run against the current runtime and matched the
checkpoint hashes for every component: PostgreSQL articles, jobs, analytics;
Neo4j articles, embeddings, jobs, companies, relationships, and vector-index
metadata. This comparison covers all selected row fields, including content,
metadata, and timestamps; it is stronger evidence than equal row counts alone.
Both methods order PostgreSQL rows by `id`; Neo4j result sets also have explicit
ordering. Neo4j hashes and the vector-index metadata checksum are unchanged.

## Evidence and interpretation

- The original checksum algorithm reproduces the approved checkpoint exactly
  from the current runtime. This rules out row-content, metadata, timestamp,
  and row-order changes within the fingerprinted fields.
- The changed algorithm parses CSV-escaped COPY output before hashing, whereas
  the old algorithm hashed COPY text-mode escaping. This changes the byte
  representation used for PostgreSQL article/job row hashes. Analytics hashes
  happen to be identical.
- The runner's direct JSON-row serialization agrees with the current
  fingerprint utility. Its aggregate fingerprint is
  `2006995e35e7ea9c674fe44e93d62b36c9604bf08e9bd66ec8e79e76e6cfbdd2`.
- Read-only evidence queries were run under PostgreSQL `REPEATABLE READ READ
  ONLY` and Neo4j `READ_ACCESS`; the corpus fingerprint was equal before and
  after all six queries. They revalidated all six revision-2 answers.
- No crawler, ETL, or scheduler container/process was running. The active
  containers were RAG, PostgreSQL, Neo4j, and Redis; the RAG container showed
  only its Python/Uvicorn application processes. PostgreSQL had no other active
  sessions at the preflight check.
- No database writes or provider calls were made during fingerprinting or
  ground-truth revalidation.

## Snapshot decision

No restorable database dump was created. PostgreSQL and Neo4j do not provide a
shared cross-database atomic snapshot in this setup; a pair of independent
dumps could not establish a single consistent experiment instant. The corpus
manifest records component hashes only and is not restorable. No database dump
is included in Git or uploaded elsewhere.

## Corpus identity

The live run uses `rag-corpus-2026-12-04-2006995e35e7ea9c`, computed from the
current runtime using the same canonical JSON-row hashing method used by the
runner. The historical checkpoint artifacts remain unchanged. The new ID
reflects the canonical fingerprint representation; it does not assert that the
underlying rows changed.

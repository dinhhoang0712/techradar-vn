# 03 — Database runtime audit

**Audit date:** 2026-12-03. All database reads were SELECT/catalog/Cypher metadata queries; PostgreSQL count queries ran inside `READ ONLY` transactions.

## PostgreSQL

Database names: `postgres`, `techradar`. The application database has one application schema (`public`) and 31 tables. Catalog inspection found primary keys and indexes throughout the schema, unique constraints on identifiers such as article source URL and technology/month analytics, and foreign keys for users, chat, posts, notifications, and related application entities.

Exact row counts for all 31 public tables:

| Table | Rows | Table | Rows |
|---|---:|---|---:|
| `activity_log` | 74,590 | `audit_log` | 46 |
| `chat_message` | 28 | `chat_session` | 8 |
| `cms_content` | 23 | `content_report` | 0 |
| `conversation` | 2 | `direct_message` | 6 |
| `dp_bronze_catalog` | 5,208 | `dp_pipeline_runs` | 249 |
| `dp_processed_articles` | 4,266 | `dp_processed_jobs` | 947 |
| `dp_tech_alias_map` | 229 | `dp_tech_alias_review_queue` | 131 |
| `dp_tech_category` | 424 | `flyway_schema_history` | 37 |
| `follow` | 1 | `notification` | 954 |
| `password_reset` | 0 | `permissions` | 14 |
| `post` | 18 | `post_comment` | 0 |
| `post_image` | 1 | `post_like` | 1 |
| `role_permissions` | 16 | `roles` | 3 |
| `settings` | 6 | `tech_analytics` | 1,662 |
| `user_avatar` | 0 | `user_profile` | 6 |
| `users` | 9 |  |  |

No personal, credential, message, or post content was selected. `pg_stat_user_tables.n_live_tup` was stale/inaccurate for multiple tables (for example, it estimated 672 rows for `activity_log` while `count(*)` returned 74,590); use direct counts or refresh statistics under a separate approved maintenance plan.

The analytics table spans 2013-04 through 2026-12 and has 438 technology names. No null or negative job/article counts were found. However, 2026-08 through 2026-12 each have zero aggregate jobs while retaining article rows and growth fields; December has 15 rows/technologies and 33 articles. July 2026 has 435 rows, 4,103 aggregate jobs and 3,662 articles. This discontinuity is a data-quality lead, not proof the recent values are synthetic.

## Neo4j

Online databases: `neo4j`, `system`.

| Node label | Count | Relationship type | Count |
|---|---:|---|---:|
| `Article` | 4,314 | `MENTIONS` | 8,600 |
| `Job` | 860 | `REQUIRES` | 5,570 |
| `Company` | 424 | `USES` | 2,958 |
| `Technology` | 402 | `RELATED_TO` | 1,386 |
| `Skill` | 385 | `NEAR_CLUSTER` | 257 |
| `Cluster` | 26 | `BELONGS_TO` | 131 |
| `Location` | 6 | `POSTED_BY` | 859 |

The `REQUIRES` total comprises 4,045 Job→Technology and 1,525 Job→Skill relationships. `POSTED_BY` links 859 of 860 Job nodes to Company nodes. A normalized Company-name duplicate scan returned zero duplicate groups. Six Job nodes lack `id`, `name`, and `url`. Technology has `pagerank_score` on 391/402 nodes.

Vector index `article_embedding_index` is `ONLINE`, 100% populated, on `Article.embedding`. All 4,314 stored Article embeddings have dimension 768. A read-only Cypher vector-index query using stored vectors returned results. This verifies index operation, but not natural-language retrieval quality.

## Qdrant

Qdrant was started from its existing container for the read-only inspection.

| Collection | Status | Points | Indexed vectors | Vector config | Payload schema |
|---|---|---:|---:|---|---|
| `articles` | Green | 240 | 0 | 768, cosine | Empty |
| `jobs` | Green | 0 | 0 | 768, cosine | Empty |

The configured indexing threshold is 10,000, so zero indexed vectors at these collection sizes may mean full-scan search rather than a failed collection. The Qdrant writer and embedding consumer are stopped. Qdrant is not the active vector backend used by RAG.

## Redis

Redis 7.4.9 is running with 0 keys, 1 connected client, and approximately 1 MB used memory. No key names or values were enumerated.

## Kafka

Kafka was started from its existing broker container; no consumer or producer application was started.

- 9 application topics plus `__consumer_offsets`.
- Data/vector topics use 3 partitions and replication factor 1; alert topics use 1 partition and replication factor 1.
- Seven consumer groups exist, none with active members; reported lag was 0.
- End offsets included 1,076 `raw_articles`, 1,076 `extracted_articles`, 1,364 `article_vectors`, and 0 `job_vectors`.

Offsets are broker metadata, not proof that a pipeline is currently processing messages. Single-replica topics have no broker-level redundancy.

## Evidence

- PostgreSQL: `psql` catalog queries; exact `count(*)` in `BEGIN READ ONLY`
- Neo4j: `SHOW DATABASES`, `SHOW INDEXES`, `SHOW CONSTRAINTS`, aggregate Cypher
- Qdrant: `GET /collections`, `GET /collections/articles`, `GET /collections/jobs`
- Redis: `DBSIZE`, `INFO` sections (no key dump)
- Kafka: `kafka-topics --list/--describe`, `kafka-consumer-groups --all-groups --describe`, `kafka-get-offsets`


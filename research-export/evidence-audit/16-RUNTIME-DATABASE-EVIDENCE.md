# Runtime database evidence (read-only)

- Observation time: `2026-12-03T13:14:13+00:00`. Started only MinIO, clustering, Neo4j, PostgreSQL and Qdrant; crawler, Data Platform, Spring API and RAG remained stopped. No migrations, ETL, writes, or user-content queries were run.
- Docker Compose state: see point-in-time statuses captured in `00-AUDIT-SUMMARY.md`. Current clustering `/health` reports `ok` and snapshot `2026-12-03-1135`.
- Neo4j label counts: `[["Article", 4314], ["Cluster", 12], ["Company", 424], ["Job", 860], ["Location", 6], ["Skill", 385], ["Technology", 387]]`.
- Neo4j relationship counts: `[["BELONGS_TO", 117], ["MENTIONS", 8316], ["NEAR_CLUSTER", 63], ["POSTED_BY", 859], ["RELATED_TO", 1419], ["REQUIRES", 5412], ["USES", 2956]]`.
- Neo4j nodes with non-null `embedding`: `[[["Article"], 4314]]`. The online vector index is recorded below.
- Neo4j indexes: `[["article_embedding_index", "VECTOR", "NODE", ["Article"], ["embedding"], "ONLINE", "vector-2.0", {"indexProvider": "vector-2.0", "indexConfig": {"vector.dimensions": 768, "vector.hnsw.m": 16, "vector.quantization.enabled": true, "vector.similarity_function": "COSINE", "vector.hnsw.ef_construction": 100}}], ["article_id_unique", "RANGE", "NODE", ["Article"], ["id"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}], ["company_id_unique", "RANGE", "NODE", ["Company"], ["id"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}], ["index_343aff4e", "LOOKUP", "NODE", null, null, "ONLINE", "token-lookup-1.0", {"indexProvider": "token-lookup-1.0", "indexConfig": {}}], ["index_f7700477", "LOOKUP", "RELATIONSHIP", null, null, "ONLINE", "token-lookup-1.0", {"indexProvider": "token-lookup-1.0", "indexConfig": {}}], ["job_id_unique", "RANGE", "NODE", ["Job"], ["id"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}], ["location_name_unique", "RANGE", "NODE", ["Location"], ["name"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}], ["skill_name_unique", "RANGE", "NODE", ["Skill"], ["name"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}], ["technology_name_unique", "RANGE", "NODE", ["Technology"], ["name"], "ONLINE", "range-1.0", {"indexProvider": "range-1.0", "indexConfig": {}}]]`. Vector index configuration evidence includes 768 dimensions and cosine similarity.
- PostgreSQL aggregate-only read query output (no job titles, names, descriptions, or account records): `SET
tech_analytics_summary|2039|438|2013-04-01|2026-12-01|8979|7668
2026-01-01|43|116|104|27
2026-02-01|30|131|87|14
2026-03-01|44|72|106|37
2026-04-01|58|22|306|55
2026-05-01|58|49|356|53
2026-06-01|90|11|1127|89
2026-07-01|435|4103|3662|7
2026-08-01|17|0|41|17
2026-09-01|16|0|45|16
2026-10-01|15|0|39|15
2026-11-01|14|0|31|14
2026-12-01|392|4045|0|0
dp_processed_jobs|947
1|V1__init_schema.sql|2026-06-26 16:48:33.548226|133|t
2|V2__user_profile.sql|2026-06-26 16:48:33.739555|22|t
3|V3__activity_and_cms.sql|2026-06-26 16:48:33.794674|59|t
4|V4__integrity_and_indexes.sql|2026-06-26 16:48:33.879636|45|t
5|V5__avatar_and_password_reset.sql|2026-06-26 16:48:33.959508|41|t
900|V900__seed_dev_admin.sql|2026-06-26 16:48:34.024296|110|t
901|V901__seed_dev_sample.sql|2026-06-26 16:48:34.154974|110|t
6|V6__notifications.sql|2026-06-26 10:11:52.61973|100|t
7|V7__data_platform.sql|2026-07-13 09:10:28.138418|33|t
902|V902__seed_dev_jobs_articles.sql|2026-07-15 09:43:51.240877|28|t
903|V903__seed_dev_activity_log.sql|2026-07-15 09:43:51.321653|21|t
904|V904__seed_dev_tech_analytics_expand.sql|2026-07-15 09:43:51.37262|21|t
905|V905__seed_dev_more_users_and_cms.sql|2026-07-15 09:43:51.417199|530|t
8|V8__social_feed.sql|2026-07-15 11:38:58.416077|107|t
9|V9__direct_messaging.sql|2026-07-15 11:59:03.142435|72|t
10|V10__user_profile_technologies_gin_index.sql|2026-07-15 15:43:37.568907|21|t
11|V11__content_reports.sql|2026-07-15 16:51:28.600532|61|t
12|V12__content_report_unique_pending_only.sql|2026-07-15 17:10:57.283869|38|t
13|V13__post_images.sql|2026-07-17 03:09:58.936731|54|t
14|V14__post_hashtags.sql|2026-07-17 03:09:59.031321|8|t
15|V15__post_company_tag.sql|2026-07-17 03:09:59.061555|6|t
16|V16__comment_threading.sql|2026-07-17 03:09:59.091482|13|t
17|V17__user_profile_preferences_json.sql|2026-07-17 10:41:24.132847|14|t
18|V18__company_industry_size.sql|2026-07-17 09:40:43.289003|16|t
19|V19__content_report_ai_suggestion.sql|2026-07-21 09:56:00.604588|27|t
20|V20__audit_log.sql|2026-07-21 09:56:00.675144|31|t
21|V21__tech_alias_map.sql|2026-07-21 09:56:00.735141|29|t
22|V22__user_profile_target_skills.sql|2026-07-22 01:24:38.462293|57|t
23|V23__dp_pipeline_runs_history_index.sql|2026-07-22 01:24:38.560777|15|t
24|V24__rbac_permissions.sql|2026-07-23 09:57:38.711773|112|t
25|V25__moderator_role.sql|2026-07-23 09:57:38.872416|8|t
26|V26__soft_delete_posts_comments.sql|2026-07-23 09:57:38.902329|26|t
27|V27__graph_analytics_permission.sql|2026-07-23 09:57:38.952922|5|t
28|V28__tech_alias_self_case_seed.sql|2026-07-23 09:57:38.97797|17|t
906|V906__seed_dev_tech_analytics_history.sql|2026-07-24 01:33:30.401883|58|t
29|V29__tech_category_map.sql|2026-07-24 04:13:54.990389|41|t
30|V30__kg_review_permission.sql|2026-07-24 13:22:21.214338|40|t`.
- `tech_analytics` rows cover months from `2013-04-01` to `2026-12-01`. August–November 2026 monthly job counts are zero in this database; December has rows and a non-zero sum. These are stored analytics values, not evidence by themselves of market decline or data fabrication.
- Flyway history reports dev seed migrations V900–V906 applied June 26–July 24, 2026. V904 was installed July 15 and V906 July 24; their source SQL describes formula-based seed/backfill series and is attached under `source-artifacts/runtime/`. Those known migrations cover months before August 2026, so they do not explain August–December 2026 rows. Provenance for those later rows remains UNKNOWN; do not treat them as market measurements without a row-level source audit.
- Qdrant collection metadata: `{"articles": {"status": "green", "points_count": 240, "indexed_vectors_count": 0, "vector_config": {"size": 768, "distance": "Cosine"}, "payload_schema": {}}, "jobs": {"status": "green", "points_count": 0, "indexed_vectors_count": 0, "vector_config": {"size": 768, "distance": "Cosine"}, "payload_schema": {}}}`.
- Historical knowledge graph health audit file found: `True` is the audit script, not a stored result. No completed runtime result artifact was found during this pass.

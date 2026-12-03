# EXP-01 test failures and remediation

## Baseline failures

The initial test run recorded two ML Clustering failures and one Web failure. The baseline JUnit files remain unchanged in `raw-test-reports/` for reproducibility.

1. `tests/test_feature_pipeline.py::test_build_client_node2vec_embedding_connects_and_isolates_correctly`
   - **Observed:** isolated technology `t3` received a non-zero 4D embedding.
   - **Root cause:** Node2Vec included isolated graph nodes in its learned vocabulary, and output generation trusted vocabulary membership without checking graph connectivity.
   - **Classification:** implementation defect against the documented zero-vector contract.
   - **Fix:** output a zero-vector for technology IDs outside the connected technology-node set, even if Node2Vec has a vocabulary entry.
   - **Verification:** full ML Clustering suite passes 84/84; see `raw-test-reports/ml-clustering-post-fix-junit.xml`.

2. `tests/test_model_lifecycle.py::test_llm_labeling_automatic_retry_logic`
   - **Observed:** the mocked successful retry payload failed current schema validation.
   - **Root cause:** fixture omitted required `is_coherent` and `coherence_reason` fields.
   - **Classification:** stale test fixture/schema drift; not evidence of a live provider failure.
   - **Fix:** make the successful mock response conform to the current required schema.
   - **Verification:** full ML Clustering suite passes 84/84.

3. `src/components/admin/LiveMetricsPanel.test.tsx::LiveMetricsPanel > shows placeholders and a connecting badge before the first snapshot arrives`
   - **Observed:** the test expected four em-dash placeholders but the current component renders five, including the job-failure count tile.
   - **Root cause:** stale placeholder count after UI expansion. The component also polled `getUnreadCount()` without a test mock, producing noisy relative-URL fetch diagnostics.
   - **Classification:** test assertion and isolation defect; no product UI change was needed.
   - **Fix:** assert five placeholders and mock the notification-count API in this component suite.
   - **Verification:** full Web suite passes 97/97; see `raw-test-reports/web-post-fix-junit.xml`.

## Post-fix result

| Suite | Baseline | Post-fix | Result |
|---|---:|---:|---|
| ML Clustering | 82/84 | 84/84 | All tests pass |
| Web | 96/97 | 97/97 | All tests pass |
| Data Platform | 98/98 | Not rerun | No changes in scope |

Post-fix ML tests ran in an ephemeral container with networking disabled, a read-only root filesystem, and a 640 MiB memory limit. Web tests ran locally with service calls mocked. Original baseline reports were preserved.

## AI RAG Core baseline

The complete RAG suite ran in an isolated container derived from the refreshed service image. The test source was mounted read-only, the container had no network, memory was capped at 3 GiB, and test environment variables used fake credentials. The actual embedding test completed from the image's model cache. Result: **97 total, 93 passed, 4 failed, 0 skipped, 0 errors in 173.542 seconds**. Raw JUnit: `raw-test-reports/ai-rag-core-junit.xml`.

1. `tests/test_summarize_service.py::test_parse_period_uses_the_real_last_day_of_30_day_months`
2. `tests/test_summarize_service.py::test_parse_period_uses_the_real_last_day_of_february`
3. `tests/test_summarize_service.py::test_parse_period_uses_the_real_last_day_of_february_in_a_leap_year`
   - **Observed:** `_parse_period()` returns day 31 for April 2026, February 2026, and February 2024.
   - **Root cause:** implementation hard-codes the last day as `31` instead of calculating the calendar month end.
   - **Classification:** implementation defect; analytics query date bounds can be invalid and omit data.
   - **Disposition:** record baseline; no code change made in EXP-01.

4. `tests/test_routes_company_insight.py::test_returns_summary_and_highlights_when_company_has_job_data`
   - **Observed:** the assertion checks the company name and context fields in the fake generator's last call, but the handler makes a second call for highlight extraction. The implementation includes the company and context in the first generation prompt; the fake records only the second prompt.
   - **Root cause:** test fixture retains only the last call while assertions intend to inspect the first call.
   - **Classification:** test instrumentation/assertion defect; not evidence that the initial prompt omitted company context.
   - **Disposition:** record baseline; no test or source change made in EXP-01.

No OpenAI API request was made. Tests used fake credentials and no network.

## Java backend current run

Maven was run in `maven:3.9.9-eclipse-temurin-21` with the repository mounted at `/workspace`, Docker socket access for Testcontainers, and Java 21. The integration harness uses fresh PostgreSQL, Neo4j, and Redis containers. The first run could not connect to Testcontainers Ryuk from the Maven container; retrying with `TESTCONTAINERS_HOST_OVERRIDE=host.docker.internal` allowed the containers to start.

The non-integration suite was then run with `-Dtest=!**/*IntegrationTest`: **1,249 tests, 0 assertion failures, 7 errors, 7 skipped**. The seven errors are test defects:

- Five `Neo4jCompanyDuplicateAdapterTest` cases throw Mockito `UnfinishedStubbingException`.
- Two `Neo4jGraphMergeAdapterTest` cases throw Mockito `UnnecessaryStubbingException`.

The full integration suite did not complete. Spring starts Kafka listeners against `localhost:9092`, which is not provided by `IntegrationTestSupport`; the retrying consumers prevented the suite from progressing, so that attempt was stopped. The temporary Testcontainers databases were cleaned up. This is an environment/test-harness blocker, separate from the seven unit-test errors.

## Ruff current run

CI pins Ruff 0.9.9. Both repository checks were executed:

- `ruff check .`: failed with **39 lint errors** (8 marked auto-fixable; no auto-fixes applied).
- `ruff format --check .`: failed because **20 files would be reformatted**.

The findings span existing application, service, and research-export files. No formatting or lint edits were applied during baseline capture.

## Scope limitations

These are unit/component test outcomes, not proof of production data quality or AI answer quality. Java integration coverage remains incomplete, and the recorded Java/Ruff findings require remediation. No live LLM calls, model training, ETL, migrations, or production data writeback occurred during remediation.

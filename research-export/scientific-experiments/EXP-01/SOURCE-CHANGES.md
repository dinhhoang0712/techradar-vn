# Source and test changes from failure remediation

Date: 2026-12-03

| File | Change | Category |
|---|---|---|
| `services/ml-clustering/src/features/graph_features.py` | Explicitly emits zero-vectors for isolated technology nodes, regardless of Node2Vec vocabulary membership. | Product source fix |
| `services/ml-clustering/tests/test_model_lifecycle.py` | Adds current required coherence fields to the mocked successful LLM response. | Test fixture correction |
| `apps/web/src/components/admin/LiveMetricsPanel.test.tsx` | Mocks unread-count API and expects the five currently rendered placeholders. | Test isolation/assertion correction |

Verification reports: `raw-test-reports/ml-clustering-post-fix-junit.xml` and `raw-test-reports/web-post-fix-junit.xml`. The baseline reports remain available as `ml-clustering-junit.xml` and `web-junit.xml`.

No dependencies, service configuration, runtime data, or model artifacts were changed. The active application container was not rebuilt or restarted; the source fix is verified by the isolated test run and still requires rebuilding the clustering image before it affects the running service.

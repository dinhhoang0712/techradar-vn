# Testing and CI evidence

- No test suite was run in this audit.
- Test report files found by workspace scan (Surefire/Failsafe/JUnit/TRX locations): `0`; coverage/JUnit named artifacts found: `0`.
- Existing unit/integration/mock test source files are not execution evidence. This export does not claim pass/fail/skip counts from source code.
- Runtime smoke evidence is limited to healthy MinIO, clustering API, Neo4j, PostgreSQL and Qdrant at observation time; evidence is service health and aggregate read-only queries, not an AI quality evaluation.
- RAG AI evaluation is separately evidenced by MLflow metrics in `01`–`04`; those metrics must not be labeled as software test results.
- GitHub Actions for exact commit `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19`: `1` success, `4` failure, `5` total. Source JSON is attached at `source-artifacts/ci/github-actions-current-commit.json`.

| Workflow | Run ID | Conclusion | Job | Failed step |
|---|---:|---|---|---|
| Data Platform CI | `47101205629` | success | test | — |
| AI RAG Core CI | `47101205613` | failure | test | Run tests |
| Python Lint | `47101205640` | failure | lint | Ruff check |
| ML Clustering CI | `47101205753` | failure | test | Run tests |
| Backend CI | `47101205680` | failure | test | Run tests |

- Run log archives returned HTTP 403; failed test counts, skipped counts, and root-cause traces are NOT_AVAILABLE. Check-run annotations only report non-zero process exit codes. Do not infer specific test failures from the step name alone.
- Latest available Web CI success is from August 28, 2026 on commit `1e1b6c126265a816b6e388dff2bff083841cc0fc`; no Web CI run was found for the audited commit.

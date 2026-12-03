# CI root-cause analysis

## Historical GitHub Actions evidence

The preceding evidence audit queried workflows for commit `d0f1fae8ceb0d0f63b3fdf36955d6adb1b8b8b19` and recorded 1 success and 4 failures across 5 workflows. Detailed failed-run logs returned HTTP 403. Thus the identity of the failing workflow steps, test totals and root causes for those exact Actions runs remain **UNKNOWN**.

## Local test evidence at the audited source revision

The current `494b416` commit adds only the audit export to its parent; application source and tests are unchanged. Isolated local execution found two ML Clustering test failures and one Web test failure. They are plausible explanations for corresponding current-workflow failures, but inaccessible historical logs prevent attributing any exact Actions run to these causes.

| Workflow area | Local evidence | Root-cause classification |
|---|---|---|
| Data Platform | 98 passed in isolated container | No local failure observed; mocked unit tests only |
| ML Clustering baseline | 82 passed, 2 failed | Node2Vec isolated-node output defect; stale LLM label fixture |
| ML Clustering post-fix | 84 passed, 0 failed | Both baseline failures remediated; isolated offline rerun |
| Web baseline | 96 passed, 1 failed | Placeholder-count assertion did not account for new tile |
| Web post-fix | 97 passed, 0 failed | Placeholder assertion and API mock corrected |
| AI RAG Core | Not run | `pytest` missing from image; real-model embedder test and host memory constraints |
| Backend | Not run | Maven missing; integration path requires isolated service containers |
| Python Ruff | Not run | Ruff missing |

The repository has no root JavaScript test script, but `apps/web/package.json` defines Vitest and that suite was run separately.

## Failure classes

- The Node2Vec test is an implementation behavior defect relative to the function's documented isolated-node contract.
- The label retry test is a test fixture/schema mismatch.
- The Web test is a stale assertion; unmocked unread-count polling also produces noisy diagnostics.
- No runtime database, configuration, external provider or CI environment cause can be assigned from the historical HTTP 403 Actions logs.

The locally observed failures were corrected after baseline capture. The original JUnit reports remain intact, and separate post-fix reports show the rerun outcomes. The source changes and evidence are listed in `SOURCE-CHANGES.md` and `test-failures.md`. Historical Actions failures still cannot be attributed without their inaccessible logs.

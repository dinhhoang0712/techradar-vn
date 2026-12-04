from __future__ import annotations

import json
import asyncio
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from pathlib import Path

from runner_core import (
    MAX_COMPLETION_TOKENS,
    MODEL,
    VARIANTS,
    GateError,
    ProviderError,
    ProviderResponse,
    QuotaTracker,
    StopRun,
    fingerprint_inputs,
    estimate_prompt_tokens,
    is_semantic_abstention,
    sanitize,
    load_resume_state,
    parse_rate_headers,
    run_rows,
    selected_branches,
    sha256_json,
    validate_account_config,
    validate_ground_truth,
)
import run_rag_pilot_v2 as pilot_adapter


def valid_config() -> dict:
    return {
        "provider": "groq",
        "model": MODEL,
        "api_budget_usd": 0,
        "concurrency": 1,
        "automatic_retries": 0,
        "model_switching": False,
        "paid_fallback": False,
        "plan_confirmed": True,
        "limits_page_verified": True,
        "model_available": True,
        "zero_cost_confirmed": True,
        "pilot_approved": True,
        "api_calls_enabled": True,
        "limits": {
            "rpm": 60,
            "rpd": 100,
            "tpm": 100000,
            "tpd": 200000,
            "remaining_requests": 100,
            "remaining_tpm": 8000,
            "remaining_tpd": 200000,
        },
    }


def candidates(corpus_fingerprint: str = "fixture-corpus") -> list[dict]:
    names = ["SEM", "TEC", "COM", "MUL", "SQL", "UNA"]
    categories = [
        "semantic_knowledge",
        "technology_job_retrieval",
        "company_location_retrieval",
        "multi_hop_comparison",
        "sql_time_series",
        "unanswerable_insufficient_evidence",
    ]
    return [
        {
            "question_id": f"{prefix}-01",
            "question": f"Question {prefix} contact test@example.com phone 0912345678",
            "category": category,
            "expected_answer": f"Answer {prefix}",
            "answerable": True,
            "expected_entities": ["fixture"],
            "relevant_evidence_ids": [f"evidence-{prefix}"],
            "evidence_queries": ["fixture.sql"],
            "evidence_results": "fixture-results.json",
            "corpus_fingerprint": corpus_fingerprint,
            "review_status": "HUMAN_REVIEWED",
        }
        for prefix, category in zip(names, categories)
    ]


def fake_retrieval(candidate: dict, variant: dict) -> dict:
    selection = None
    if variant["name"] in {"D", "E", "F"}:
        selection = {"use_graph": True, "use_sql_analytics": False, "graph_expansion_depth": 1}
    return {
        "selected_branches": selected_branches(variant, selection),
        "branches": {"vector": [], "graph": [{"id": candidate["question_id"]}]},
        "successful_branches": ["vector", "graph"],
        "retrieved_evidence_ids": [candidate["question_id"]],
        "contexts": ["safe context"],
        "messages": [{"role": "user", "content": candidate["question"] + "\nUse safe context"}],
    }


def fake_response(content: str = "A grounded answer") -> ProviderResponse:
    return ProviderResponse(
        content=content,
        finish_reason="stop",
        usage={"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        headers={
            "x-ratelimit-remaining-requests": "99",
            "x-ratelimit-remaining-tokens": "7985",
        },
        reasoning_effort="low",
    )


class VariantIsolationTests(unittest.TestCase):
    def test_a_vector_only_and_no_adaptive_selector(self):
        self.assertEqual(
            selected_branches(VARIANTS[0]),
            {"vector": True, "graph": False, "sql": False, "expansion": False, "unified_rerank": False},
        )

    def test_b_graph_only_and_no_adaptive_selector(self):
        self.assertEqual(
            selected_branches(VARIANTS[1]),
            {"vector": False, "graph": True, "sql": False, "expansion": False, "unified_rerank": False},
        )

    def test_c_fixed_all_retrieval_baseline(self):
        self.assertEqual(
            selected_branches(VARIANTS[2]),
            {"vector": True, "graph": True, "sql": True, "expansion": False, "unified_rerank": False},
        )

    def test_d_e_f_are_selector_variants_with_only_declared_differences(self):
        choice = {"use_graph": True, "use_sql_analytics": False, "graph_expansion_depth": 2}
        d, e, f = [selected_branches(variant, choice) for variant in VARIANTS[3:]]
        self.assertEqual(d, {"vector": True, "graph": True, "sql": False, "expansion": False, "unified_rerank": False})
        self.assertEqual(e, {"vector": True, "graph": True, "sql": False, "expansion": True, "unified_rerank": False})
        self.assertEqual(f, {"vector": True, "graph": True, "sql": False, "expansion": True, "unified_rerank": True})

    def test_d_e_f_require_explicit_adaptive_selection(self):
        for variant in VARIANTS[3:]:
            with self.subTest(variant=variant["name"]), self.assertRaises(ValueError):
                selected_branches(variant)


class GateTests(unittest.TestCase):
    def test_shipped_account_config_is_locked_before_client_creation(self):
        rate_config_path = Path(__file__).parents[1] / "RATE-LIMIT-CONFIG.json"
        config = json.loads(rate_config_path.read_text(encoding="utf-8"))
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_unknown_free_plan_state_is_rejected(self):
        config = valid_config()
        config["plan_confirmed"] = False
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_unverified_limits_page_is_rejected(self):
        config = valid_config()
        config["limits_page_verified"] = False
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_unverified_model_availability_is_rejected(self):
        config = valid_config()
        config["model_available"] = False
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_unknown_quota_is_rejected(self):
        config = valid_config()
        config["limits"]["remaining_tpm"] = None
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_non_groq_provider_is_rejected(self):
        config = valid_config()
        config["provider"] = "openai"
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_wrong_model_is_rejected(self):
        config = valid_config()
        config["model"] = "another-model"
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_unapproved_pilot_is_rejected(self):
        config = valid_config()
        config["pilot_approved"] = False
        with self.assertRaises(GateError):
            validate_account_config(config)

    def test_nonzero_budget_and_paid_fallback_are_rejected(self):
        for key, value in (("api_budget_usd", 0.01), ("paid_fallback", True)):
            config = valid_config()
            config[key] = value
            with self.subTest(key=key), self.assertRaises(GateError):
                validate_account_config(config)

    def test_rate_config_uses_real_top_level_concurrency_schema(self):
        raw = json.loads((Path(__file__).parents[1] / "RATE-LIMIT-CONFIG.json").read_text(encoding="utf-8"))
        raw.update({
            "api_calls_enabled": True,
            "zero_cost_confirmed": True,
            "model_availability_confirmed": True,
            "pilot_approved": True,
        })
        raw["account_effective_limits"].update({
            "plan_confirmed": True, "limits_page_verified": True,
            "rpm": 30, "rpd": 1000, "tpm": 8000, "tpd": 200000,
            "remaining_requests": 10, "remaining_tpm": 8000, "remaining_tpd": 200000,
        })
        mapped = pilot_adapter._runtime_config(raw)
        self.assertEqual(mapped["concurrency"], 1)
        validate_account_config(mapped)
        shipped = json.loads((Path(__file__).parents[1] / "RATE-LIMIT-CONFIG.json").read_text(encoding="utf-8"))
        self.assertFalse(shipped["api_calls_enabled"])


class ResponseAndQuotaTests(unittest.TestCase):
    def test_empty_http_200_content_is_not_success(self):
        from runner_core import classify_response

        self.assertEqual(classify_response(fake_response("")), ("EMPTY_OUTPUT", ""))

    def test_nonempty_generation_and_abstention_are_distinct(self):
        from runner_core import ABSTENTION, classify_response

        self.assertEqual(classify_response(fake_response("Answer")), ("GENERATED", "Answer"))
        self.assertEqual(classify_response(fake_response(ABSTENTION)), ("ABSTAINED", ABSTENTION))

    def test_semantic_abstention_variants_are_detected(self):
        self.assertTrue(is_semantic_abstention("Hiện chưa đủ dữ liệu để kết luận."))
        self.assertTrue(is_semantic_abstention("There is insufficient evidence to determine this."))
        self.assertFalse(is_semantic_abstention("Python xuất hiện trong bài viết."))

    def test_finish_reason_length_is_preserved_for_truncation_detection(self):
        response = ProviderResponse("Partial response", "length", {}, {})
        self.assertEqual(response.finish_reason, "length")

    def test_multilingual_token_reservation_is_not_characters_divided_by_four(self):
        text = "Việc làm kỹ sư AI tại Hà Nội"
        messages = [{"role": "user", "content": text}]
        self.assertGreaterEqual(estimate_prompt_tokens(messages), len(text.encode("utf-8")) + 1024)

    def test_context_sanitizer_redacts_credentials_before_provider_payload(self):
        cleaned = sanitize("mail a@example.com key gsk_abcdefghijklmnopqrstuv")
        self.assertNotIn("a@example.com", cleaned)
        self.assertNotIn("gsk_abcdefghijklmnopqrstuv", cleaned)

    def test_rate_limit_headers_are_allowlisted_and_parsed(self):
        parsed = parse_rate_headers(
            {
                "X-RateLimit-Remaining-Requests": "11",
                "X-RateLimit-Limit-Tokens": "8000",
                "Retry-After": "30",
                "Authorization": "Bearer should-not-survive",
            }
        )
        self.assertEqual(parsed["x-ratelimit-remaining-requests"], 11)
        self.assertEqual(parsed["x-ratelimit-limit-tokens"], 8000)
        self.assertEqual(parsed["retry-after"], 30)
        self.assertNotIn("authorization", parsed)

    def test_rate_reset_headers_parse_duration_values(self):
        parsed = parse_rate_headers(
            {
                "x-ratelimit-reset-requests": "2m30s",
                "x-ratelimit-reset-tokens": "4.5s",
            }
        )
        self.assertEqual(parsed["x-ratelimit-reset-requests"], 150)
        self.assertEqual(parsed["x-ratelimit-reset-tokens"], 4)

    def test_daily_quota_counter_does_not_reset_at_minute_boundary(self):
        now = [6000.0]
        limits = valid_config()["limits"] | {
            "rpm": 10,
            "rpd": 2,
            "remaining_requests": 10,
        }
        quota = QuotaTracker(limits, clock=lambda: now[0])
        quota.reserve(10)
        quota.reserve(10)
        now[0] += 61
        with self.assertRaises(StopRun):
            quota.reserve(10)

    def test_multiple_requests_obey_rpm_and_minute_boundary(self):
        now = [6000.0]
        limits = valid_config()["limits"] | {"rpm": 2, "rpd": 5, "remaining_requests": 5}
        quota = QuotaTracker(limits, clock=lambda: now[0])
        quota.reserve(10)
        quota.reserve(10)
        with self.assertRaises(StopRun):
            quota.reserve(10)
        now[0] += 61
        quota.reserve(10)
        self.assertEqual(quota.day_request_count, 3)

    def test_quota_exhaustion_prevents_request_reservation(self):
        limits = valid_config()["limits"] | {"remaining_requests": 0}
        with self.assertRaises(StopRun):
            QuotaTracker(limits).reserve(100)

    def test_authentication_and_rate_limit_errors_are_terminal(self):
        from runner_core import record_provider_error

        for status in (401, 403, 429):
            result = record_provider_error(ProviderError(status, "provider error"))
            self.assertTrue(result["stop_run"])
        self.assertEqual(record_provider_error(ProviderError(401, "bad"))["status"], "AUTH_ERROR")
        self.assertEqual(record_provider_error(ProviderError(429, "slow"))["status"], "RATE_LIMITED")


class PersistenceAndResumeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.result_path = self.root / "rows.jsonl"
        self.manifest_path = self.root / "run.json"
        self.corpus, self.config = fingerprint_inputs({"fingerprint_sha256": "a" * 64}, VARIANTS)

    def tearDown(self):
        self.temp.cleanup()

    def _run(self, generate, quota=None, hook=None):
        return run_rows(
            candidates=candidates(self.corpus),
            account_config=valid_config(),
            corpus_fingerprint=self.corpus,
            config_fingerprint=self.config,
            result_path=self.result_path,
            manifest_path=self.manifest_path,
            quota=quota or QuotaTracker(valid_config()["limits"]),
            retrieve=fake_retrieval,
            generate=generate,
            checkpoint_hook=hook,
        )

    def test_valid_nonempty_run_is_sequential_and_preserves_answer(self):
        calls = []

        def generate(messages, cap):
            calls.append((messages, cap))
            return fake_response()

        manifest = self._run(generate)
        rows = [json.loads(line) for line in self.result_path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(calls), 36)
        self.assertTrue(all(cap == MAX_COMPLETION_TOKENS for _, cap in calls))
        self.assertEqual(manifest["status"], "COMPLETED")
        self.assertEqual(rows[0]["expected_answer"], "Answer COM")
        self.assertIn("GENERATED", {row["status"] for row in rows})
        self.assertIn("end_to_end_sequential", rows[0]["latency_seconds"])
        self.assertFalse(rows[0]["latency_seconds"]["production_parallel_latency_claim"])
        self.assertFalse(rows[0]["completion_truncated"])
        self.assertIsNone(manifest["cold_start_latency_seconds"])
        self.assertIsNone(manifest["model_warmup_latency_seconds"])

    def test_empty_output_checkpoints_then_stops(self):
        with self.assertRaises(StopRun):
            self._run(lambda messages, cap: fake_response(""))
        row = json.loads(self.result_path.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(row["status"], "EMPTY_OUTPUT")
        self.assertEqual(json.loads(self.manifest_path.read_text())["status"], "PARTIAL")

    def test_auth_failure_checkpoints_then_stops_without_retry(self):
        calls = []

        def fail(messages, cap):
            calls.append(1)
            raise ProviderError(401, "unauthorized")

        with self.assertRaises(StopRun):
            self._run(fail)
        self.assertEqual(len(calls), 1)
        row = json.loads(self.result_path.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(row["status"], "AUTH_ERROR")

    def test_rate_limit_failure_checkpoints_then_stops_without_retry(self):
        calls = []

        def fail(messages, cap):
            calls.append(1)
            raise ProviderError(429, "limited", {"Retry-After": "60"})

        with self.assertRaises(StopRun):
            self._run(fail)
        self.assertEqual(len(calls), 1)
        row = json.loads(self.result_path.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(row["rate_limit_headers"]["retry-after"], 60)

    def test_quota_exhaustion_stops_before_second_generation(self):
        calls = []
        limits = valid_config()["limits"] | {"remaining_requests": 1}
        with self.assertRaises(StopRun):
            self._run(
                lambda messages, cap: calls.append(1)
                or ProviderResponse("Answer", "stop", {"total_tokens": 15}, {}),
                QuotaTracker(limits),
            )
        self.assertEqual(len(calls), 1)

    def test_interrupted_request_is_persisted_and_not_duplicated_on_resume(self):
        issued = []

        def stop_after_first(count):
            if count == 1:
                raise KeyboardInterrupt()

        with self.assertRaises(KeyboardInterrupt):
            self._run(lambda messages, cap: issued.append(1) or fake_response(), hook=stop_after_first)
        first = json.loads(self.result_path.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(first["status"], "GENERATED")
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["completed_rows"], 1)

        resumed_calls = []
        result = self._run(lambda messages, cap: resumed_calls.append(1) or fake_response())
        self.assertEqual(len(issued), 1)
        self.assertEqual(len(resumed_calls), 35)
        self.assertEqual(result["status"], "COMPLETED")

    def test_partial_in_progress_row_is_not_reissued(self):
        effective_config = sha256_json(
            {
                "runner_config_fingerprint": self.config,
                "candidate_fingerprint": sha256_json(candidates(self.corpus)),
                "vector_index_metadata_fingerprint": None,
            }
        )

        records = {
            ("SEM-01", "A", 1): {
                "question_id": "SEM-01",
                "variant": "A",
                "repeat_id": 1,
                "status": "IN_PROGRESS",
                "corpus_fingerprint": self.corpus,
                "config_fingerprint": effective_config,
            }
        }
        from runner_core import persist_checkpoint

        persist_checkpoint(
            self.result_path,
            self.manifest_path,
            records,
            {"corpus_fingerprint": self.corpus, "config_fingerprint": effective_config},
        )
        calls = []
        self._run(lambda messages, cap: calls.append(1) or fake_response())
        self.assertEqual(len(calls), 35)

    def test_changed_corpus_and_config_are_rejected(self):
        self._run(lambda messages, cap: fake_response())
        with self.assertRaises(StopRun):
            load_resume_state(self.result_path, self.manifest_path, "changed", self.config)
        with self.assertRaises(StopRun):
            load_resume_state(self.result_path, self.manifest_path, self.corpus, "changed")

    def test_runtime_fingerprint_change_after_question_batch_checkpoints_and_stops(self):
        observed = [self.corpus, "changed-corpus"]
        calls = []
        with self.assertRaises(StopRun):
            run_rows(
                candidates=candidates(self.corpus),
                account_config=valid_config(),
                corpus_fingerprint=self.corpus,
                config_fingerprint=self.config,
                result_path=self.result_path,
                manifest_path=self.manifest_path,
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=fake_retrieval,
                generate=lambda messages, cap: calls.append(1) or fake_response(),
                current_corpus_fingerprint=lambda: observed.pop(0),
            )
        self.assertEqual(len(calls), 6)
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["stop_reason"], "RUNTIME_CORPUS_CHANGED")
        self.assertEqual(manifest["observed_corpus_fingerprint"], "changed-corpus")

    def test_runtime_fingerprint_is_checked_before_resume_requests(self):
        calls = []
        with self.assertRaises(StopRun):
            run_rows(
                candidates=candidates(self.corpus),
                account_config=valid_config(),
                corpus_fingerprint=self.corpus,
                config_fingerprint=self.config,
                result_path=self.result_path,
                manifest_path=self.manifest_path,
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=fake_retrieval,
                generate=lambda messages, cap: calls.append(1) or fake_response(),
                current_corpus_fingerprint=lambda: "different-corpus",
            )
        self.assertEqual(calls, [])

    def test_runtime_vector_index_metadata_mismatch_is_rejected(self):
        observed = {
            "corpus_fingerprint": self.corpus,
            "vector_index_metadata_checksum": "changed-index",
        }
        with self.assertRaises(StopRun):
            run_rows(
                candidates=candidates(self.corpus),
                account_config=valid_config(),
                corpus_fingerprint=self.corpus,
                config_fingerprint=self.config,
                vector_index_metadata_fingerprint="expected-index",
                result_path=self.result_path,
                manifest_path=self.manifest_path,
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=fake_retrieval,
                generate=lambda messages, cap: self.fail("provider must not be called"),
                current_corpus_fingerprint=lambda: observed,
            )

    def test_changed_candidate_set_rejects_resume_before_provider_call(self):
        self._run(lambda messages, cap: fake_response())
        changed = candidates(self.corpus)
        changed[0]["expected_answer"] = "Changed after checkpoint"
        calls = []
        with self.assertRaises(StopRun):
            run_rows(
                candidates=changed,
                account_config=valid_config(),
                corpus_fingerprint=self.corpus,
                config_fingerprint=self.config,
                result_path=self.result_path,
                manifest_path=self.manifest_path,
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=fake_retrieval,
                generate=lambda messages, cap: calls.append(1) or fake_response(),
            )
        self.assertEqual(calls, [])

    def test_retrieval_failure_is_checkpointed_without_provider_call(self):
        calls = []

        def broken_retrieval(candidate, variant):
            raise RuntimeError("database connection details must be suppressed")

        with self.assertRaises(StopRun):
            run_rows(
                candidates=candidates(self.corpus),
                account_config=valid_config(),
                corpus_fingerprint=self.corpus,
                config_fingerprint=self.config,
                result_path=self.result_path,
                manifest_path=self.manifest_path,
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=broken_retrieval,
                generate=lambda messages, cap: calls.append(1) or fake_response(),
            )
        row = json.loads(self.result_path.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(row["status"], "RETRIEVAL_ERROR")
        self.assertNotIn("database connection details", row["error_message"])
        self.assertEqual(calls, [])

    def test_result_checksum_mismatch_is_rejected(self):
        self._run(lambda messages, cap: fake_response())
        self.result_path.write_text(self.result_path.read_text() + "{}", encoding="utf-8")
        with self.assertRaises(StopRun):
            load_resume_state(self.result_path, self.manifest_path, self.corpus, self.config)

    def test_context_capture_redacts_pii_and_preserves_candidate_evidence(self):
        self._run(lambda messages, cap: fake_response())
        rows = [json.loads(line) for line in self.result_path.read_text(encoding="utf-8").splitlines()]
        self.assertNotIn("test@example.com", rows[0]["context_capture"]["sanitized_context"])
        self.assertNotIn("0912345678", rows[0]["context_capture"]["sanitized_context"])
        sem_row = next(row for row in rows if row["question_id"] == "SEM-01")
        self.assertEqual(sem_row["relevant_evidence_ids"], ["evidence-SEM"])
        self.assertEqual(sem_row["retrieved_evidence_ids"], ["SEM-01"])

    def test_atomic_persistence_leaves_no_temp_file(self):
        self._run(lambda messages, cap: fake_response())
        self.assertFalse(list(self.root.glob("*.tmp")))

    def test_ground_truth_requires_answer_and_reviewed_evidence(self):
        sample = candidates()
        sample[0]["expected_answer"] = None
        with self.assertRaises(GateError):
            validate_ground_truth(sample)

    def test_corpus_fingerprint_comes_from_actual_manifest_component_checksum(self):
        manifest = json.loads(
            (Path(__file__).parents[2] / "checkpoint-3" / "CORPUS-MANIFEST.json").read_text(encoding="utf-8")
        )
        corpus, _ = fingerprint_inputs(manifest, VARIANTS)
        self.assertEqual(corpus, manifest["fingerprint_sha256"])


class ActualAdapterIntegrationTests(unittest.TestCase):
    def _dependencies(self):
        return {
            "settings": SimpleNamespace(sql_analytics_months=12, graph_max_hops=2, rerank_top_k=5),
            "extract_query_entities": Mock(return_value={
                "technologies": ["Python"], "companies": [], "job_titles": [],
            }),
            "select_strategy": Mock(return_value=SimpleNamespace(
                use_graph=True, use_sql_analytics=True, graph_expansion_depth=1,
                tech_names=["Python"], company_names=[],
            )),
            "vector_search": AsyncMock(return_value=[{"id": "article-1", "content": "Python article"}]),
            "graph_search": AsyncMock(return_value={
                "jobs": [{"id": "job-1"}], "companies": [], "entities": [],
                "job_titles": [], "related_tech": [],
            }),
            "sql_analytics_search": AsyncMock(return_value=[{
                "technology_name": "Python", "month": "2026-12-01",
                "job_count": 145, "article_count": 0,
            }]),
            "expand_subgraph": AsyncMock(return_value=[]),
            "rerank": Mock(side_effect=lambda query, rows, top_k: rows),
            "rerank_context": Mock(side_effect=lambda query, articles, jobs, companies, analytics, settings: {
                "articles": articles, "jobs": jobs, "companies": companies, "analytics": analytics,
            }),
            "build_messages": Mock(return_value=[{"role": "user", "content": "safe prompt"}]),
        }

    def test_actual_adapter_awaits_async_dependency_and_tracks_stages(self):
        deps = self._dependencies()
        retrieve = pilot_adapter._build_retriever(deps)
        state = asyncio.run(retrieve({"question": "Python?"}, VARIANTS[0]))
        deps["vector_search"].assert_awaited_once_with("Python?", top_k=5)
        deps["graph_search"].assert_not_awaited()
        rerank_call = deps["rerank"].call_args
        self.assertIsInstance(rerank_call.args[0], str)
        self.assertIsInstance(rerank_call.args[1], list)
        self.assertIsInstance(rerank_call.args[2], int)
        prompt_call = deps["build_messages"].call_args
        self.assertIsInstance(prompt_call.args[0], str)
        self.assertIsInstance(prompt_call.args[1], list)
        self.assertIsInstance(prompt_call.args[2], dict)
        self.assertTrue(state["selected_branches"]["vector"])
        self.assertEqual(state["branches"]["vector"][0]["id"], "article-1")
        self.assertIn("prompt_build", state["stage_latencies_seconds"])

    def test_actual_adapter_dry_run_with_mocked_provider_all_variants(self):
        deps = self._dependencies()
        deps["vector_search"].return_value = []
        loop_ids = []

        async def vector_on_current_loop(query, top_k):
            loop_ids.append(id(asyncio.get_running_loop()))
            return []

        deps["vector_search"].side_effect = vector_on_current_loop
        retrieve = pilot_adapter._build_retriever(deps)
        with tempfile.TemporaryDirectory() as temp:
            from runner_core import run_rows

            root = Path(temp)
            corpus = "fixture-corpus"
            calls = []
            result = run_rows(
                candidates=candidates(corpus),
                account_config=valid_config(),
                corpus_fingerprint=corpus,
                config_fingerprint="fixture-config",
                result_path=root / "rows.jsonl",
                manifest_path=root / "run.json",
                quota=QuotaTracker(valid_config()["limits"]),
                retrieve=retrieve,
                generate=lambda messages, cap: calls.append(messages) or fake_response(),
            )
            self.assertEqual(result["status"], "COMPLETED")
            self.assertEqual(len(calls), 36)
            self.assertEqual(deps["vector_search"].await_count, 30)
            self.assertEqual(len(set(loop_ids)), 1)
            self.assertEqual(deps["graph_search"].await_count, 30)
            self.assertEqual(deps["sql_analytics_search"].await_count, 24)
            self.assertEqual(deps["expand_subgraph"].await_count, 12)
            self.assertEqual(deps["rerank_context"].call_count, 6)
            rows = [json.loads(line) for line in (root / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
            vector_row = next(row for row in rows if row["variant"] == "A")
            self.assertIn("vector", vector_row["executed_branches"])
            self.assertIn("vector", vector_row["successful_branches"])
            self.assertNotIn("vector", vector_row["non_empty_branches"])
            self.assertEqual(deps["build_messages"].call_count, 36)
            first_prompt_call = deps["build_messages"].call_args_list[0]
            self.assertIsInstance(first_prompt_call.args[0], str)
            self.assertIsInstance(first_prompt_call.args[1], list)
            self.assertIsInstance(first_prompt_call.args[2], dict)
            sql_call = deps["sql_analytics_search"].call_args
            self.assertIsInstance(sql_call.args[0], list)
            self.assertIsInstance(sql_call.kwargs["months"], int)
            rerank_context_call = deps["rerank_context"].call_args
            self.assertIsInstance(rerank_context_call.args[0], str)
            self.assertIsInstance(rerank_context_call.args[1], list)
            self.assertIsInstance(rerank_context_call.args[2], list)
            self.assertIsInstance(rerank_context_call.args[4], list)

    def test_actual_prompt_builder_drops_older_sql_month_from_analytics_context(self):
        from app.core.prompt_builder import build_messages

        messages = build_messages(
            "Compare July and December 2026",
            [],
            sql_data=[
                {"technology_name": "Python", "month": "2026-07-01", "job_count": 145, "article_count": 44},
                {"technology_name": "Python", "month": "2026-12-01", "job_count": 145, "article_count": 0},
            ],
        )
        prompt = "\n".join(message["content"] for message in messages)
        self.assertIn("2026-12", prompt)
        self.assertNotIn("2026-07", prompt)


if __name__ == "__main__":
    unittest.main(verbosity=2)

from __future__ import annotations

import json
import tempfile
import unittest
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
    load_resume_state,
    parse_rate_headers,
    run_rows,
    selected_branches,
    sha256_json,
    validate_account_config,
    validate_ground_truth,
)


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


class ResponseAndQuotaTests(unittest.TestCase):
    def test_empty_http_200_content_is_not_success(self):
        from runner_core import classify_response

        self.assertEqual(classify_response(fake_response("")), ("EMPTY_OUTPUT", ""))

    def test_nonempty_generation_and_abstention_are_distinct(self):
        from runner_core import ABSTENTION, classify_response

        self.assertEqual(classify_response(fake_response("Answer")), ("GENERATED", "Answer"))
        self.assertEqual(classify_response(fake_response(ABSTENTION)), ("ABSTAINED", ABSTENTION))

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
        self.corpus, self.config = fingerprint_inputs({"snapshot": "frozen-test"}, VARIANTS)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)

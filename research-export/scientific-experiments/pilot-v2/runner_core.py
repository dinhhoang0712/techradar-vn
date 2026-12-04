"""Research-only, fail-closed RAG pilot orchestration.

This module has no provider SDK dependency. Tests exercise it with offline fakes.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import os
import re
import tempfile
import time
import asyncio
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Iterable

MODEL = "openai/gpt-oss-120b"
ABSTENTION = "Tôi không tìm thấy thông tin liên quan trong dữ liệu hiện có."
MAX_COMPLETION_TOKENS = 1024
MAX_PILOT_ROWS = 36
MAX_LOCAL_SESSION_TOKEN_BUDGET = 200000
RPM_WINDOW_SAFETY_MARGIN_SECONDS = 0.1
PROMPT_FORMATTING_HEADROOM = 128
MAX_PROMPT_INPUT_TOKENS = 6800
ALLOWED_HEADERS = {
    "retry-after",
    "x-ratelimit-limit-requests",
    "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-requests",
    "x-ratelimit-remaining-tokens",
    "x-ratelimit-reset-requests",
    "x-ratelimit-reset-tokens",
}

VARIANTS: tuple[dict[str, Any], ...] = (
    {"name": "A", "selector": False, "vector": True, "graph": False, "sql": False, "expansion": False, "unified_rerank": False},
    {"name": "B", "selector": False, "vector": False, "graph": True, "sql": False, "expansion": False, "unified_rerank": False},
    {"name": "C", "selector": False, "vector": True, "graph": True, "sql": True, "expansion": False, "unified_rerank": False},
    {"name": "D", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": False, "unified_rerank": False},
    {"name": "E", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": True, "unified_rerank": False},
    {"name": "F", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": True, "unified_rerank": True},
)


class GateError(RuntimeError):
    """Raised before any provider client is constructed."""


class StopRun(RuntimeError):
    """Raised when provider status, quota, or integrity requires a hard stop."""


class ProviderError(RuntimeError):
    def __init__(self, status_code: int, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.headers = headers or {}


@dataclass(frozen=True)
class ProviderResponse:
    content: str | None
    finish_reason: str | None
    usage: dict[str, Any]
    headers: dict[str, str]
    reasoning_effort: str | None = "low"


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def sanitize(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", text)
    text = re.sub(r"(?<!\w)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\w)", "[REDACTED_PHONE]", text)
    text = re.sub(r"\b(?:sk-proj-|sk-|gsk_)[A-Za-z0-9_-]{16,}\b", "[REDACTED_API_KEY]", text)
    text = re.sub(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b", "[REDACTED_TOKEN]", text)
    return text


@lru_cache(maxsize=1)
def _prompt_token_encoding():
    try:
        import tiktoken
    except ImportError as exc:
        raise GateError("Pilot token budgeting requires the gpt-oss o200k tokenizer.") from exc
    return tiktoken.get_encoding("o200k_base")


def estimate_prompt_input_tokens(messages: list[dict[str, str]]) -> int:
    """Estimate model-tokenized messages, Harmony framing, and provider-formatting headroom."""
    encoding = _prompt_token_encoding()
    message_tokens = sum(
        len(encoding.encode(str(message.get("role", "user")), disallowed_special=()))
        + len(encoding.encode(str(message.get("content", "")), disallowed_special=()))
        + 3
        for message in messages
    )
    return message_tokens + PROMPT_FORMATTING_HEADROOM


def estimate_prompt_tokens(messages: list[dict[str, str]]) -> int:
    """Reserve estimated prompt input plus the configured maximum completion."""
    return estimate_prompt_input_tokens(messages) + MAX_COMPLETION_TOKENS


def validate_account_config(config: dict[str, Any]) -> None:
    """Validate provider approval and either account limits or bounded local limits."""
    if config.get("provider") != "groq":
        raise GateError("Only provider='groq' is allowed.")
    if config.get("model") != MODEL:
        raise GateError(f"Model must be exactly {MODEL}.")
    if config.get("api_budget_usd") != 0:
        raise GateError("API budget must be exactly 0 USD.")
    if config.get("concurrency") != 1:
        raise GateError("Concurrency must be exactly 1.")
    if config.get("automatic_retries", 0) != 0:
        raise GateError("Automatic retries are forbidden.")
    if config.get("model_switching", False) or config.get("paid_fallback", False):
        raise GateError("Model switching and paid fallback are forbidden.")
    conservative_mode = config.get("quota_mode") == "conservative_pilot"
    if (
        config.get("plan_confirmed") is not True
        or config.get("model_available") is not True
        or config.get("zero_cost_confirmed") is not True
    ):
        raise GateError("Free Plan, model availability, and zero-cost state are not confirmed.")
    if not conservative_mode and config.get("limits_page_verified") is not True:
        raise GateError("Live account limits are not confirmed.")
    if config.get("pilot_approved") is not True:
        raise GateError("The bounded pilot has not been explicitly approved.")
    if config.get("api_calls_enabled") is not True:
        raise GateError("API calls are disabled in the local rate-limit configuration.")
    if config.get("max_prompt_input_tokens") not in (None, MAX_PROMPT_INPUT_TOKENS):
        raise GateError(f"Prompt input cap must be exactly {MAX_PROMPT_INPUT_TOKENS} tokens.")

    limits = config.get("limits") or {}
    required_limits = ("rpm", "rpd", "tpm", "remaining_requests", "remaining_tpm")
    if not conservative_mode:
        required_limits += ("tpd", "remaining_tpd")
    for key in required_limits:
        value = limits.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise GateError(f"Quota field {key!r} is unknown or non-positive.")
    if conservative_mode:
        if limits["rpm"] != 1:
            raise GateError("Conservative Pilot Mode requires a local RPM ceiling of exactly 1.")
        if limits.get("tpd") is not None or limits.get("remaining_tpd") is not None:
            raise GateError("Unknown account TPD values must remain null in Conservative Pilot Mode.")
        budget = limits.get("local_session_token_budget")
        if (
            not isinstance(budget, int)
            or isinstance(budget, bool)
            or not 1 <= budget <= MAX_LOCAL_SESSION_TOKEN_BUDGET
        ):
            raise GateError(
                f"Local session token budget must be between 1 and {MAX_LOCAL_SESSION_TOKEN_BUDGET}."
            )


def validate_ground_truth(candidates: list[dict[str, Any]]) -> None:
    if len(candidates) != 6:
        raise GateError("Pilot requires exactly six development candidates, one per category.")
    if len({row.get("category") for row in candidates}) != 6:
        raise GateError("Pilot requires six distinct categories.")
    for row in candidates:
        if not all(isinstance(row.get(field), str) and row[field].strip() for field in ("question_id", "category", "question", "expected_answer")):
            raise GateError(f"{row.get('question_id', '<unknown>')} has incomplete ground truth.")
        if not isinstance(row.get("answerable"), bool):
            raise GateError(f"{row['question_id']} needs a boolean answerability label.")
        if not isinstance(row.get("expected_entities"), list):
            raise GateError(f"{row['question_id']} needs an expected_entities list.")
        if not isinstance(row["relevant_evidence_ids"], list) or not row["relevant_evidence_ids"]:
            raise GateError(f"{row['question_id']} needs at least one reviewed evidence ID.")
        if not isinstance(row.get("evidence_queries"), list) or not row["evidence_queries"]:
            raise GateError(f"{row['question_id']} needs reproducible evidence queries.")
        if not isinstance(row.get("evidence_results"), str) or not row["evidence_results"].strip():
            raise GateError(f"{row['question_id']} needs a saved evidence result reference.")
        if not isinstance(row.get("corpus_fingerprint"), str) or not row["corpus_fingerprint"].strip():
            raise GateError(f"{row['question_id']} needs a corpus fingerprint.")
        if row.get("review_status") != "HUMAN_REVIEWED":
            raise GateError(f"{row['question_id']} is not HUMAN_REVIEWED.")


def selected_branches(
    variant: dict[str, Any],
    adaptive_selection: dict[str, Any] | None = None,
) -> dict[str, bool]:
    """Resolve branch selection; A/B/C are fixed and never call the selector."""
    name = variant["name"]
    if name == "A":
        return {"vector": True, "graph": False, "sql": False, "expansion": False, "unified_rerank": False}
    if name == "B":
        return {"vector": False, "graph": True, "sql": False, "expansion": False, "unified_rerank": False}
    if name == "C":
        return {"vector": True, "graph": True, "sql": True, "expansion": False, "unified_rerank": False}
    if name not in {"D", "E", "F"} or adaptive_selection is None:
        raise ValueError(f"Variant {name!r} needs a valid adaptive selection.")
    return {
        "vector": True,
        "graph": bool(adaptive_selection.get("use_graph")),
        "sql": bool(adaptive_selection.get("use_sql_analytics")),
        "expansion": bool(variant["expansion"] and adaptive_selection.get("graph_expansion_depth", 0)),
        "unified_rerank": bool(variant["unified_rerank"]),
    }


def _duration_seconds(value: str) -> int | float | None:
    value = value.strip().lower()
    if not value:
        return None
    try:
        return max(0, int(float(value)))
    except ValueError:
        match = re.fullmatch(
            r"(?:(?P<hours>\d+(?:\.\d+)?)h)?(?:(?P<minutes>\d+(?:\.\d+)?)m)?(?:(?P<seconds>\d+(?:\.\d+)?)s)?",
            value,
        )
        if not match or not any(match.groupdict().values()):
            return None
        seconds = (
            float(match.group("hours") or 0) * 3600
            + float(match.group("minutes") or 0) * 60
            + float(match.group("seconds") or 0)
        )
        return max(0, int(seconds))


def parse_rate_headers(headers: dict[str, Any]) -> dict[str, str | int | float | None]:
    normalized = {str(key).lower(): str(value) for key, value in headers.items()}
    result: dict[str, str | int | float | None] = {}
    for key in ALLOWED_HEADERS:
        raw = normalized.get(key)
        if raw is None:
            continue
        if key == "retry-after":
            duration = _duration_seconds(raw)
            if duration is not None:
                result[key] = duration
            else:
                try:
                    reset = parsedate_to_datetime(raw)
                    result[key] = max(0, int((reset - datetime.now(timezone.utc)).total_seconds()))
                except (TypeError, ValueError, OverflowError):
                    result[key] = None
        elif key in {
            "x-ratelimit-limit-requests",
            "x-ratelimit-limit-tokens",
            "x-ratelimit-remaining-requests",
            "x-ratelimit-remaining-tokens",
        }:
            try:
                result[key] = int(raw)
            except ValueError:
                result[key] = None
        elif key.startswith("x-ratelimit-reset-"):
            result[key] = _duration_seconds(raw)
        else:
            result[key] = raw
    return result


class QuotaTracker:
    """Sequential request/token accounting with provider response limit updates."""

    def __init__(
        self,
        limits: dict[str, int],
        clock: Callable[[], float] = time.time,
        sleeper: Callable[[float], None] = time.sleep,
    ):
        self.limits = dict(limits)
        self.clock = clock
        self.sleeper = sleeper
        self.request_count = 0
        self.total_request_count = 0
        self.token_count = 0
        self.day_request_count = 0
        self.day_token_count = 0
        self.minute_start = int(clock() // 60)
        self.day_start = int(clock() // 86400)
        self.remaining_requests = limits["remaining_requests"]
        self.remaining_tpm = limits["remaining_tpm"]
        self.remaining_tpd = limits.get("remaining_tpd")
        self.local_session_token_budget = limits.get("local_session_token_budget")
        self.local_session_tokens_used = 0
        self.last_headers: dict[str, str | int | float | None] = {}
        self.request_times: deque[float] = deque()
        self.token_reservations: deque[tuple[float, int]] = deque()

    def _reset_minute_window(self, now: float) -> None:
        minute = int(now // 60)
        if minute != self.minute_start:
            self.minute_start = minute
            self.request_count = 0
            self.token_count = 0
            self.remaining_tpm = self.limits["tpm"]

    def reserve(self, estimated_tokens: int) -> None:
        now = self.clock()
        self._reset_minute_window(now)
        day = int(now // 86400)
        if day != self.day_start:
            self.day_start, self.day_request_count, self.day_token_count = day, 0, 0
        if (
            self.remaining_requests <= 0
            or self.remaining_tpm <= 0
            or (isinstance(self.remaining_tpd, int) and self.remaining_tpd <= 0)
        ):
            raise StopRun("Provider reported no remaining quota.")
        if self.local_session_token_budget is not None:
            if self.local_session_tokens_used + estimated_tokens > self.local_session_token_budget:
                raise StopRun("Local session token budget would be exceeded.")
        rpm_window_seconds = 60 + RPM_WINDOW_SAFETY_MARGIN_SECONDS
        while self.request_times and self.request_times[0] <= now - rpm_window_seconds:
            self.request_times.popleft()
        while self.token_reservations and self.token_reservations[0][0] <= now - 60:
            _, expired_tokens = self.token_reservations.popleft()
            self.token_count = max(0, self.token_count - expired_tokens)
        if len(self.request_times) + 1 > self.limits["rpm"]:
            wait_until = self.request_times[0] + rpm_window_seconds
            while now < wait_until:
                wait_seconds = wait_until - now
                self.sleeper(min(wait_seconds, 1.0))
                now = self.clock()
                self._reset_minute_window(now)
            while self.request_times and self.request_times[0] <= now - rpm_window_seconds:
                    self.request_times.popleft()
        if len(self.request_times) + 1 > self.remaining_requests:
            raise StopRun("Request quota would be exceeded.")
        if self.day_request_count + 1 > self.limits["rpd"]:
            raise StopRun("Daily request quota would be exceeded.")
        if self.token_count + estimated_tokens > self.limits["tpm"]:
            raise StopRun("Token-per-minute quota would be exceeded.")
        if isinstance(self.limits.get("tpd"), int) and self.day_token_count + estimated_tokens > self.limits["tpd"]:
            raise StopRun("Token-per-day quota would be exceeded.")
        if estimated_tokens > self.remaining_tpm:
            raise StopRun("Estimated tokens exceed the remaining TPM quota.")
        if isinstance(self.remaining_tpd, int) and estimated_tokens > self.remaining_tpd:
            raise StopRun("Estimated tokens exceed the remaining TPD quota.")
        self.request_count += 1
        self.total_request_count += 1
        self.token_count += estimated_tokens
        self.day_request_count += 1
        self.day_token_count += estimated_tokens
        self.local_session_tokens_used += estimated_tokens
        self.remaining_requests -= 1
        self.request_times.append(now)
        self.token_reservations.append((now, estimated_tokens))

    def record_response(self, headers: dict[str, Any], usage: dict[str, Any]) -> None:
        parsed = parse_rate_headers(headers)
        self.last_headers = parsed
        if "retry-after" in parsed:
            raise StopRun(f"Provider supplied Retry-After={parsed['retry-after']}; checkpoint and stop.")
        for key, field in (
            ("x-ratelimit-remaining-requests", "remaining_requests"),
            ("x-ratelimit-remaining-tokens", "remaining_tokens"),
            ("x-ratelimit-limit-requests", "rpd"),
            ("x-ratelimit-limit-tokens", "tpm"),
        ):
            value = parsed.get(key)
            if isinstance(value, int):
                self.limits[field] = value
                if "remaining" in key:
                    if field == "remaining_tokens":
                        self.remaining_tpm = value
                    else:
                        setattr(self, field, value)
        actual = int(usage.get("total_tokens") or 0)
        if actual:
            estimated = int(usage.get("estimated_tokens") or 0)
            self.token_count = max(0, self.token_count - estimated) + actual
            self.day_token_count = max(0, self.day_token_count - estimated) + actual
            if self.local_session_token_budget is not None:
                self.local_session_tokens_used = max(0, self.local_session_tokens_used - estimated) + actual
            if self.token_reservations:
                request_time, _ = self.token_reservations.pop()
                self.token_reservations.append((request_time, actual))
            if isinstance(self.remaining_tpd, int):
                self.remaining_tpd = max(0, self.remaining_tpd - actual)
            if not isinstance(parsed.get("x-ratelimit-remaining-tokens"), int):
                self.remaining_tpm = max(0, self.remaining_tpm - actual)

    def seed_completed_request(
        self,
        total_tokens: int,
        completed_at: str | None,
        remaining_requests: int | None,
    ) -> None:
        """Account for an exactly reused completed row without reserving a new request."""
        if total_tokens <= 0:
            raise GateError("A reused request must have positive provider-reported token usage.")
        if (
            self.local_session_token_budget is not None
            and self.local_session_tokens_used + total_tokens > self.local_session_token_budget
        ):
            raise StopRun("Reused request usage exceeds the local session token budget.")

        self.total_request_count += 1
        self.day_request_count += 1
        self.day_token_count += total_tokens
        self.local_session_tokens_used += total_tokens
        if isinstance(remaining_requests, int) and not isinstance(remaining_requests, bool):
            self.remaining_requests = min(self.remaining_requests, remaining_requests)
        else:
            self.remaining_requests = max(0, self.remaining_requests - 1)

        try:
            request_time = datetime.fromisoformat((completed_at or "").replace("Z", "+00:00")).timestamp()
        except (TypeError, ValueError, OverflowError):
            return
        now = self.clock()
        if request_time <= now and request_time > now - 60:
            self.request_count += 1
            self.token_count += total_tokens
            self.remaining_tpm = max(0, self.remaining_tpm - total_tokens)
            self.request_times.append(request_time)
            self.token_reservations.append((request_time, total_tokens))

    def snapshot(self) -> dict[str, Any]:
        return {
            "limits": dict(self.limits),
            "requests_this_minute": self.request_count,
            "requests_today": self.day_request_count,
            "generation_requests_total": self.total_request_count,
            "estimated_tokens_this_minute": self.token_count,
            "estimated_tokens_today": self.day_token_count,
            "remaining_requests": self.remaining_requests,
            "remaining_tpm": self.remaining_tpm,
            "remaining_tpd": self.remaining_tpd,
            "local_session_token_budget": self.local_session_token_budget,
            "local_session_tokens_used": self.local_session_tokens_used,
            "last_rate_limit_headers": dict(self.last_headers),
        }


def atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def load_resume_state(
    result_path: Path,
    manifest_path: Path,
    corpus_fingerprint: str,
    config_fingerprint: str,
) -> dict[tuple[str, str, int], dict[str, Any]]:
    if not manifest_path.exists() and not result_path.exists():
        return {}
    if not manifest_path.exists() or not result_path.exists():
        raise StopRun("Incomplete checkpoint pair; refusing to resume.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("corpus_fingerprint") != corpus_fingerprint:
        raise StopRun("Corpus fingerprint changed; refusing resume.")
    if manifest.get("config_fingerprint") != config_fingerprint:
        raise StopRun("Configuration fingerprint changed; refusing resume.")
    payload = result_path.read_bytes()
    if manifest.get("results_sha256") != hashlib.sha256(payload).hexdigest():
        raise StopRun("Checkpoint result checksum mismatch; refusing resume.")
    records: dict[tuple[str, str, int], dict[str, Any]] = {}
    for line in payload.decode("utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("corpus_fingerprint") != corpus_fingerprint or row.get("config_fingerprint") != config_fingerprint:
            raise StopRun("Result row fingerprint mismatch; refusing resume.")
        key = (row["question_id"], row["variant"], int(row["repeat_id"]))
        if key in records:
            raise StopRun(f"Duplicate checkpoint row {key!r}; refusing resume.")
        records[key] = row
    return records


def persist_checkpoint(
    result_path: Path,
    manifest_path: Path,
    records: dict[tuple[str, str, int], dict[str, Any]],
    manifest: dict[str, Any],
) -> None:
    ordered = sorted(records.values(), key=lambda row: (row["question_id"], row["variant"], row["repeat_id"]))
    payload = b"".join(canonical_json(row) + b"\n" for row in ordered)
    atomic_write(result_path, payload)
    manifest = {**manifest, "updated_at": datetime.now(timezone.utc).isoformat(), "completed_rows": len(ordered)}
    manifest["results_sha256"] = hashlib.sha256(payload).hexdigest()
    atomic_write(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8") + b"\n")


def row_key(question_id: str, variant: str, repeat_id: int = 1) -> tuple[str, str, int]:
    return (question_id, variant, repeat_id)


def classify_response(response: ProviderResponse) -> tuple[str, str]:
    content = (response.content or "").strip()
    if not content:
        return "EMPTY_OUTPUT", ""
    if is_semantic_abstention(content):
        return "ABSTAINED", content
    return "GENERATED", sanitize(content)


def is_semantic_abstention(content: str) -> bool:
    """Conservative local cue check; final correctness remains a semantic review task."""
    normalized = re.sub(r"\s+", " ", content.casefold()).strip()
    cues = (
        "không tìm thấy thông tin",
        "không đủ thông tin",
        "chưa đủ thông tin",
        "không đủ dữ liệu",
        "chưa đủ dữ liệu",
        "không thể xác định",
        "không có đủ bằng chứng",
        "không thể kết luận",
        "insufficient information",
        "insufficient evidence",
        "cannot determine",
        "not enough information",
    )
    return any(cue in normalized for cue in cues)


def record_provider_error(exc: ProviderError) -> dict[str, Any]:
    headers = parse_rate_headers(exc.headers)
    status = {
        401: "AUTH_ERROR",
        403: "AUTH_ERROR",
        429: "RATE_LIMITED",
    }.get(exc.status_code, "PROVIDER_ERROR")
    return {
        "status": status,
        "http_status": exc.status_code,
        "error_type": "HTTP_STATUS_ERROR",
        "error_message": sanitize(str(exc))[:500],
        "rate_limit_headers": headers,
        "stop_run": True,
    }


async def _run_rows_async(
    *,
    candidates: list[dict[str, Any]],
    account_config: dict[str, Any],
    corpus_fingerprint: str,
    config_fingerprint: str,
    result_path: Path,
    manifest_path: Path,
    quota: QuotaTracker,
    retrieve: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]],
    generate: Callable[[list[dict[str, str]], int], ProviderResponse],
    checkpoint_hook: Callable[[int], None] | None = None,
    current_corpus_fingerprint: Callable[[], str] | None = None,
    vector_index_metadata_fingerprint: str | None = None,
    seed_rows: list[dict[str, Any]] | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    validate_account_config(account_config)
    validate_ground_truth(candidates)
    if any(row["corpus_fingerprint"] != corpus_fingerprint for row in candidates):
        raise GateError("Ground-truth corpus fingerprint does not match the run corpus.")
    if len(candidates) * len(VARIANTS) > MAX_PILOT_ROWS:
        raise GateError(f"Pilot cannot exceed {MAX_PILOT_ROWS} generation rows.")
    candidate_fingerprint = sha256_json(candidates)
    effective_config_fingerprint = sha256_json(
        {
            "runner_config_fingerprint": config_fingerprint,
            "candidate_fingerprint": candidate_fingerprint,
            "vector_index_metadata_fingerprint": vector_index_metadata_fingerprint,
        }
    )
    def runtime_fingerprint_matches(observed: Any) -> bool:
        if isinstance(observed, dict):
            return (
                observed.get("corpus_fingerprint") == corpus_fingerprint
                and (
                    vector_index_metadata_fingerprint is None
                    or observed.get("vector_index_metadata_checksum") == vector_index_metadata_fingerprint
                )
            )
        return observed == corpus_fingerprint and vector_index_metadata_fingerprint is None

    def record_observed_fingerprint(observed: Any) -> None:
        if isinstance(observed, dict):
            base_manifest["observed_corpus_fingerprint"] = observed.get("corpus_fingerprint")
            base_manifest["observed_vector_index_metadata_checksum"] = observed.get(
                "vector_index_metadata_checksum"
            )
        else:
            base_manifest["observed_corpus_fingerprint"] = observed

    initial_observation = None
    if current_corpus_fingerprint:
        initial_observation = current_corpus_fingerprint()
        if inspect.isawaitable(initial_observation):
            initial_observation = await initial_observation
        if not runtime_fingerprint_matches(initial_observation):
            raise StopRun("Runtime corpus fingerprint differs before run/resume; no rows were merged.")
    existing_manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {}
    )
    records = load_resume_state(
        result_path,
        manifest_path,
        corpus_fingerprint,
        effective_config_fingerprint,
    )
    base_manifest = {
        "schema_version": 2,
        "run_id": existing_manifest.get("run_id")
        or run_id
        or f"groq-free-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
        "started_at": existing_manifest.get("started_at") or datetime.now(timezone.utc).isoformat(),
        "provider": "groq",
        "provider_plan": "free",
        "model": MODEL,
        "status": "RUNNING",
        "planned_questions": len(candidates),
        "planned_variants": len(VARIANTS),
        "planned_rows": len(candidates) * len(VARIANTS),
        "corpus_fingerprint": corpus_fingerprint,
        "vector_index_metadata_fingerprint": vector_index_metadata_fingerprint,
        "config_fingerprint": effective_config_fingerprint,
        "candidate_fingerprint": candidate_fingerprint,
        "api_budget_usd": 0,
        "retry_limit": 0,
        "automatic_retries": 0,
        "paid_fallback": False,
        "model_switching": False,
        "concurrency": 1,
        "maximum_generation_requests": MAX_PILOT_ROWS,
        "generation_requests_reserved": quota.total_request_count,
        "local_rpm_ceiling": quota.limits.get("rpm"),
        "local_rpm_safety_margin_seconds": RPM_WINDOW_SAFETY_MARGIN_SECONDS,
        "local_session_token_budget": quota.local_session_token_budget,
        "api_cost_usd": 0,
        "reasoning_effort": "low",
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
        "max_prompt_input_tokens": MAX_PROMPT_INPUT_TOKENS,
        "approved_local_session_token_budget": MAX_LOCAL_SESSION_TOKEN_BUDGET,
        "token_estimation": {
            "encoding": "o200k_base",
            "harmony_framing_tokens_per_message": 3,
            "provider_formatting_headroom_tokens": PROMPT_FORMATTING_HEADROOM,
            "completion_reservation_tokens": MAX_COMPLETION_TOKENS,
        },
        "latency_clock": "time.perf_counter",
        "latency_scope": "sequential research orchestrator; not production parallel-pipeline latency",
        "cold_start_latency_seconds": None,
        "model_warmup_latency_seconds": None,
        "corpus_fingerprint_checks": [],
    }

    def record_fingerprint_check(stage: str, observed: Any) -> bool:
        matches = runtime_fingerprint_matches(observed)
        if isinstance(observed, dict):
            observed_corpus = observed.get("corpus_fingerprint")
            observed_vector_index = observed.get("vector_index_metadata_checksum")
        else:
            observed_corpus = observed
            observed_vector_index = None
        base_manifest["corpus_fingerprint_checks"].append(
            {
                "stage": stage,
                "observed_at": datetime.now(timezone.utc).isoformat(),
                "corpus_fingerprint": observed_corpus,
                "vector_index_metadata_checksum": observed_vector_index,
                "matches_expected": matches,
            }
        )
        record_observed_fingerprint(observed)
        return matches

    if initial_observation is not None:
        record_fingerprint_check("before_run", initial_observation)
    seeded_provenance = []
    if seed_rows:
        if records:
            raise GateError("Seed rows may only initialize a new run, not be merged into a resume checkpoint.")
        candidate_by_id = {candidate["question_id"]: candidate for candidate in candidates}
        variant_by_name = {variant["name"]: variant for variant in VARIANTS}
        for seed in seed_rows:
            source_row = seed.get("row")
            source_manifest = seed.get("source_manifest") or {}
            if not isinstance(source_row, dict):
                raise GateError("A reused row is missing its source result.")
            if (
                source_manifest.get("provider") != "groq"
                or source_manifest.get("provider_plan") != "free"
                or source_manifest.get("model") != MODEL
                or source_manifest.get("api_budget_usd") != 0
                or source_manifest.get("api_cost_usd") != 0
                or not source_manifest.get("run_id")
                or source_manifest.get("results_sha256") != seed.get("source_results_sha256")
            ):
                raise GateError("Source run provenance does not confirm Groq Free Tier and zero cost.")
            if sha256_json(source_row) != seed.get("source_row_sha256"):
                raise GateError("Source row checksum mismatch; refusing reuse.")
            question_id = source_row.get("question_id")
            variant_name = source_row.get("variant")
            candidate = candidate_by_id.get(question_id)
            variant = variant_by_name.get(variant_name)
            if candidate is None or variant is None:
                raise GateError("Reused row does not map to a planned question and variant.")
            if (
                source_row.get("provider") != "groq"
                or source_row.get("model") != MODEL
                or source_row.get("status") not in {"GENERATED", "ABSTAINED"}
                or source_row.get("stop_run") is True
                or source_row.get("repeat_id") != 1
                or source_row.get("corpus_fingerprint") != corpus_fingerprint
                or source_row.get("question") != candidate["question"]
                or source_row.get("expected_answer") != candidate["expected_answer"]
                or source_row.get("answerable") != candidate["answerable"]
                or source_row.get("ground_truth_status") != candidate["review_status"]
                or source_row.get("relevant_evidence_ids") != candidate["relevant_evidence_ids"]
                or source_row.get("variant_config") != variant
            ):
                raise GateError("Reused row no longer matches approved ground truth or run design.")

            state = retrieve(candidate, variant)
            if inspect.isawaitable(state):
                state = await state
            messages = [
                {
                    "role": str(message.get("role", "user")),
                    "content": sanitize(str(message.get("content", ""))),
                }
                for message in (state.get("messages") or [])
            ]
            prompt_context = "\n".join(message["content"] for message in messages)
            current_prompt_sha256 = hashlib.sha256(prompt_context.encode("utf-8")).hexdigest()
            prior_prompt_sha256 = (source_row.get("context_capture") or {}).get("context_sha256")
            if not prior_prompt_sha256 or current_prompt_sha256 != prior_prompt_sha256:
                raise GateError("Reused row prompt hash differs from the current capped prompt.")
            if estimate_prompt_input_tokens(messages) > MAX_PROMPT_INPUT_TOKENS:
                raise GateError("Reused row prompt exceeds the approved input-token cap.")
            if current_corpus_fingerprint:
                observed = current_corpus_fingerprint()
                if inspect.isawaitable(observed):
                    observed = await observed
                if not runtime_fingerprint_matches(observed):
                    raise StopRun("Runtime corpus changed while verifying a reused row.")

            usage = source_row.get("usage") or {}
            total_tokens = usage.get("total_tokens")
            if not isinstance(total_tokens, int) or isinstance(total_tokens, bool):
                raise GateError("Reused row lacks provider-reported total token usage.")
            rate_headers = source_row.get("rate_limit_headers") or {}
            remaining_requests = rate_headers.get("x-ratelimit-remaining-requests")
            quota.seed_completed_request(
                total_tokens,
                source_row.get("completed_at"),
                remaining_requests if isinstance(remaining_requests, int) else None,
            )
            key = row_key(question_id, variant_name, int(source_row.get("repeat_id", 1)))
            if key in records:
                raise GateError("Duplicate reused row.")
            reused_row = dict(source_row)
            reused_row["config_fingerprint"] = effective_config_fingerprint
            reused_row["prompt_evidence_ids"] = list(state.get("prompt_evidence_ids") or [])
            reused_row["context_truncation"] = state.get("context_truncation")
            reused_row["seed_provenance"] = {
                "source_run_id": source_manifest.get("run_id"),
                "source_results_sha256": seed.get("source_results_sha256"),
                "source_row_sha256": seed.get("source_row_sha256"),
                "original_config_fingerprint": source_row.get("config_fingerprint"),
                "verified_prompt_sha256": current_prompt_sha256,
                "prompt_hash_match": True,
            }
            records[key] = reused_row
            seeded_provenance.append(
                {
                    "question_id": question_id,
                    "variant": variant_name,
                    "source_run_id": source_manifest.get("run_id"),
                    "prompt_sha256": current_prompt_sha256,
                    "total_tokens": total_tokens,
                }
            )
        base_manifest["seeded_rows"] = seeded_provenance
    base_manifest["quota_state"] = quota.snapshot()
    persist_checkpoint(result_path, manifest_path, records, base_manifest)
    issued = 0
    try:
        for candidate in candidates:
            for variant in VARIANTS:
                key = row_key(candidate["question_id"], variant["name"])
                if key in records:
                    continue
                end_to_end_started = time.perf_counter()
                retrieval_started = time.perf_counter()
                try:
                    state = retrieve(candidate, variant)
                    if inspect.isawaitable(state):
                        state = await state
                    retrieval_latency = time.perf_counter() - retrieval_started
                except Exception as exc:
                    row = {
                        "provider": "groq",
                        "model": MODEL,
                        "variant": variant["name"],
                        "repeat_id": 1,
                        "question_id": candidate["question_id"],
                        "category": candidate["category"],
                        "expected_answer": candidate["expected_answer"],
                        "ground_truth_status": candidate["review_status"],
                        "status": "RETRIEVAL_ERROR",
                        "error_type": type(exc).__name__,
                        "error_message": "Read-only retrieval stage failed; details suppressed.",
                        "request_started_at": datetime.now(timezone.utc).isoformat(),
                        "completed_at": datetime.now(timezone.utc).isoformat(),
                        "corpus_fingerprint": corpus_fingerprint,
                        "config_fingerprint": effective_config_fingerprint,
                    }
                    records[key] = row
                    base_manifest["status"] = "PARTIAL"
                    base_manifest["quota_state"] = quota.snapshot()
                    persist_checkpoint(result_path, manifest_path, records, base_manifest)
                    raise StopRun(f"Stopping after retrieval error for {key}.") from None
                branches = dict(state.get("branches") or {})
                selected = state.get("selected_branches") or {}
                branch_counts = {
                    name: len(values or [])
                    for name, values in branches.items()
                }
                successful_names = set(state.get("successful_branches") or branch_counts)
                contexts = state.get("contexts") or []
                messages = [
                    {
                        "role": str(message.get("role", "user")),
                        "content": sanitize(str(message.get("content", ""))),
                    }
                    for message in (state.get("messages") or [])
                ]
                prompt_context = "\n".join(message["content"] for message in messages)
                estimated_tokens = estimate_prompt_tokens(messages)
                quota.reserve(estimated_tokens)
                request_started = datetime.now(timezone.utc).isoformat()
                row = {
                    "provider": "groq",
                    "model": MODEL,
                    "variant": variant["name"],
                    "variant_config": variant,
                    "repeat_id": 1,
                    "question_id": candidate["question_id"],
                    "category": candidate["category"],
                    "question": candidate["question"],
                    "expected_answer": candidate["expected_answer"],
                    "answerable": candidate["answerable"],
                    "ground_truth_status": candidate["review_status"],
                    "relevant_evidence_ids": list(candidate["relevant_evidence_ids"]),
                    "retrieved_evidence_ids": list(state.get("retrieved_evidence_ids") or []),
                    "prompt_evidence_ids": list(
                        state.get("prompt_evidence_ids")
                        or state.get("retrieved_evidence_ids")
                        or []
                    ),
                    "context_truncation": state.get("context_truncation"),
                    "selected_branches": selected,
                    "executed_branches": sorted(branch_counts),
                    "successful_branches": sorted(successful_names),
                    "non_empty_branches": sorted(name for name, count in branch_counts.items() if count > 0),
                    "branch_result_counts": branch_counts,
                    "context_capture": {
                        "sanitized_context": prompt_context,
                        "context_sha256": hashlib.sha256(prompt_context.encode("utf-8")).hexdigest(),
                    },
                    "request_started_at": request_started,
                    "completed_at": None,
                    "corpus_fingerprint": corpus_fingerprint,
                    "config_fingerprint": effective_config_fingerprint,
                    "status": "IN_PROGRESS",
                    "generated_answer": "",
                }
                records[key] = row
                base_manifest["generation_requests_reserved"] = quota.total_request_count
                base_manifest["quota_state"] = quota.snapshot()
                persist_checkpoint(result_path, manifest_path, records, base_manifest)
                try:
                    generation_started = time.perf_counter()
                    response = generate(messages, MAX_COMPLETION_TOKENS)
                    generation_latency = time.perf_counter() - generation_started
                    usage = dict(response.usage or {})
                    usage["estimated_tokens"] = estimated_tokens
                    quota.record_response(response.headers, usage)
                    status, generated = classify_response(response)
                    outcome = {
                        "status": status,
                        "generated_answer": generated,
                        "finish_reason": response.finish_reason,
                        "completion_truncated": response.finish_reason == "length",
                        "abstention_detection": {
                            "detected": is_semantic_abstention(response.content or ""),
                            "method": "local_semantic_cues_requires_human_semantic_review",
                        },
                        "reasoning_effort": response.reasoning_effort,
                        "usage": usage,
                        "rate_limit_headers": parse_rate_headers(response.headers),
                        "error_type": None,
                        "error_message": None,
                        "stop_run": False,
                    }
                except ProviderError as exc:
                    generation_latency = time.perf_counter() - generation_started
                    outcome = record_provider_error(exc)
                except StopRun as exc:
                    generation_latency = time.perf_counter() - generation_started
                    outcome = {
                        "status": "RATE_LIMITED" if "retry-after" in quota.last_headers else "QUOTA_ERROR",
                        "error_type": "RATE_LIMIT_OR_QUOTA_STOP",
                        "error_message": sanitize(str(exc))[:300],
                        "rate_limit_headers": dict(quota.last_headers),
                        "stop_run": True,
                    }
                row.update(outcome)
                row["completed_at"] = datetime.now(timezone.utc).isoformat()
                row["latency_seconds"] = {
                    "retrieval_total": round(retrieval_latency, 6),
                    **{
                        name: round(float(value), 6)
                        for name, value in (state.get("stage_latencies_seconds") or {}).items()
                    },
                    "generation": round(generation_latency, 6),
                    "end_to_end_sequential": round(time.perf_counter() - end_to_end_started, 6),
                    "production_parallel_latency_claim": False,
                }
                records[key] = row
                issued += 1
                base_manifest["generation_requests_reserved"] = quota.total_request_count
                base_manifest["quota_state"] = quota.snapshot()
                base_manifest["status"] = "PARTIAL" if row["stop_run"] or row["status"] != "GENERATED" else "RUNNING"
                persist_checkpoint(result_path, manifest_path, records, base_manifest)
                if current_corpus_fingerprint:
                    observed_fingerprint = current_corpus_fingerprint()
                    if inspect.isawaitable(observed_fingerprint):
                        observed_fingerprint = await observed_fingerprint
                    matches = record_fingerprint_check(
                        f"during_after_generation:{candidate['question_id']}:{variant['name']}",
                        observed_fingerprint,
                    )
                    if not matches:
                        base_manifest["status"] = "PARTIAL"
                        base_manifest["stop_reason"] = "RUNTIME_CORPUS_CHANGED"
                        persist_checkpoint(result_path, manifest_path, records, base_manifest)
                        raise StopRun("Runtime corpus changed after a generation row; checkpointed and stopped.")
                    persist_checkpoint(result_path, manifest_path, records, base_manifest)
                if checkpoint_hook:
                    checkpoint_hook(issued)
                if row["stop_run"] or row["status"] == "EMPTY_OUTPUT":
                    raise StopRun(f"Stopping after row {key}: {row['status']}.")
        if current_corpus_fingerprint:
            observed_fingerprint = current_corpus_fingerprint()
            if inspect.isawaitable(observed_fingerprint):
                observed_fingerprint = await observed_fingerprint
            matches = record_fingerprint_check("after_run", observed_fingerprint)
            if not matches:
                base_manifest["status"] = "PARTIAL"
                base_manifest["stop_reason"] = "RUNTIME_CORPUS_CHANGED"
                persist_checkpoint(result_path, manifest_path, records, base_manifest)
                raise StopRun("Runtime corpus changed at run completion; checkpointed and stopped.")
        base_manifest["status"] = (
            "COMPLETED"
            if len(records) == base_manifest["planned_rows"]
            and all(row.get("status") in {"GENERATED", "ABSTAINED"} for row in records.values())
            else "PARTIAL"
        )
    except BaseException as exc:
        base_manifest["status"] = "PARTIAL"
        base_manifest["stop_reason"] = base_manifest.get("stop_reason") or type(exc).__name__
        if isinstance(exc, StopRun):
            base_manifest["stop_reason_detail"] = sanitize(str(exc))[:300]
        persist_checkpoint(result_path, manifest_path, records, base_manifest)
        raise
    persist_checkpoint(result_path, manifest_path, records, base_manifest)
    return base_manifest


def run_rows(**kwargs: Any) -> dict[str, Any]:
    """Run one sequential pilot on a single event loop shared by async DB clients."""
    return asyncio.run(_run_rows_async(**kwargs))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def fingerprint_inputs(corpus_manifest: dict[str, Any], variants: Iterable[dict[str, Any]]) -> tuple[str, str]:
    corpus = (
        corpus_manifest.get("fingerprint_sha256")
        or corpus_manifest.get("corpus_fingerprint_sha256")
        or corpus_manifest.get("corpus_fingerprint")
    )
    if not isinstance(corpus, str) or not re.fullmatch(r"[a-f0-9]{64}", corpus):
        raise GateError("Corpus manifest must provide the SHA-256 of corpus components.")
    config = sha256_json(
        {
            "provider": "groq",
            "model": MODEL,
            "variants": list(variants),
            "reasoning_effort": "low",
            "max_completion_tokens": MAX_COMPLETION_TOKENS,
            "retries": 0,
            "concurrency": 1,
        }
    )
    return corpus, config

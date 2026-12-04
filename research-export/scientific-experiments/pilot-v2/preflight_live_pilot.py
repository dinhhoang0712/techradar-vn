"""Read-only validation of prompt budgets and the candidate seed row."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from run_rag_pilot_v2 import (
    CORPUS_CHECKSUMS_PATH,
    CORPUS_MANIFEST_PATH,
    GROUND_TRUTH_PATH,
    OUTPUT_DIR,
    SEED_MANIFEST_PATH,
    SEED_RESULT_PATH,
    _build_retriever,
    _runtime_corpus_fingerprint,
)
from runner_core import (
    MAX_COMPLETION_TOKENS,
    MAX_LOCAL_SESSION_TOKEN_BUDGET,
    MAX_PROMPT_INPUT_TOKENS,
    VARIANTS,
    estimate_prompt_input_tokens,
    load_jsonl,
    sanitize,
    sha256_json,
)


async def _active_postgres_writer_count() -> int:
    from app.db.postgres_client import get_session_factory
    from sqlalchemy import text

    async with get_session_factory()() as session:
        async with session.begin():
            await session.execute(text("SET TRANSACTION READ ONLY"))
            result = await session.execute(
                text(
                    """
                    SELECT count(*)
                    FROM pg_stat_activity
                    WHERE datname = current_database()
                      AND pid <> pg_backend_pid()
                      AND backend_xid IS NOT NULL
                      AND state IN ('active', 'idle in transaction', 'idle in transaction (aborted)')
                    """
                )
            )
            return int(result.scalar_one())


def _load_seed() -> tuple[dict[str, Any] | None, str | None]:
    if not SEED_RESULT_PATH or not SEED_MANIFEST_PATH:
        return None, "seed result/manifest paths were not configured"
    payload = SEED_RESULT_PATH.read_bytes()
    manifest = json.loads(SEED_MANIFEST_PATH.read_text(encoding="utf-8"))
    digest = hashlib.sha256(payload).hexdigest()
    if manifest.get("results_sha256") != digest:
        return None, "historical seed result checksum does not match its manifest"
    rows = [json.loads(line) for line in payload.decode("utf-8").splitlines() if line.strip()]
    row = next(
        (item for item in rows if item.get("question_id") == "SEM-01" and item.get("variant") == "A"),
        None,
    )
    if row is None:
        return None, "historical result does not contain SEM-01/A"
    return {
        "row": row,
        "manifest": manifest,
        "results_sha256": digest,
        "row_sha256": sha256_json(row),
    }, None


async def main() -> None:
    manifest = json.loads(CORPUS_MANIFEST_PATH.read_text(encoding="utf-8"))
    checksums = json.loads(CORPUS_CHECKSUMS_PATH.read_text(encoding="utf-8"))
    candidates = load_jsonl(GROUND_TRUTH_PATH)
    expected_corpus = (
        manifest.get("fingerprint_sha256")
        or manifest.get("corpus_fingerprint_sha256")
        or manifest.get("corpus_fingerprint")
    )
    expected_vector_checksum = checksums["vector_index_metadata_checksum"]
    before_writers = await _active_postgres_writer_count()
    before = await _runtime_corpus_fingerprint()
    seed, seed_error = _load_seed()
    retrieve = _build_retriever()
    rows = []
    for candidate in candidates:
        for variant in VARIANTS:
            state = await retrieve(candidate, variant)
            messages = [
                {
                    "role": str(message.get("role", "user")),
                    "content": sanitize(str(message.get("content", ""))),
                }
                for message in (state.get("messages") or [])
            ]
            prompt_context = "\n".join(message["content"] for message in messages)
            row = {
                "question_id": candidate["question_id"],
                "variant": variant["name"],
                "prompt_sha256": hashlib.sha256(prompt_context.encode("utf-8")).hexdigest(),
                "estimated_prompt_input_tokens": estimate_prompt_input_tokens(messages),
                "request_reservation_tokens": (
                    estimate_prompt_input_tokens(messages) + MAX_COMPLETION_TOKENS
                ),
                "context_truncation": state.get("context_truncation"),
            }
            rows.append(row)
    after = await _runtime_corpus_fingerprint()
    after_writers = await _active_postgres_writer_count()

    seed_match = False
    if seed:
        candidate = next(item for item in candidates if item["question_id"] == "SEM-01")
        seed_row = seed["row"]
        seed_match = (
            seed_row.get("provider") == "groq"
            and seed_row.get("model") == "openai/gpt-oss-120b"
            and seed_row.get("variant") == "A"
            and seed_row.get("variant_config") == VARIANTS[0]
            and seed_row.get("repeat_id") == 1
            and seed_row.get("status") in {"GENERATED", "ABSTAINED"}
            and seed_row.get("stop_run") is not True
            and seed_row.get("corpus_fingerprint") == expected_corpus
            and seed_row.get("question") == candidate["question"]
            and seed_row.get("expected_answer") == candidate["expected_answer"]
            and seed_row.get("answerable") == candidate["answerable"]
            and seed_row.get("ground_truth_status") == candidate["review_status"]
            and seed_row.get("relevant_evidence_ids") == candidate["relevant_evidence_ids"]
            and isinstance((seed_row.get("usage") or {}).get("total_tokens"), int)
            and (seed_row.get("context_capture") or {}).get("context_sha256")
            == next(
                item["prompt_sha256"]
                for item in rows
                if item["question_id"] == candidate["question_id"] and item["variant"] == "A"
            )
            and seed["manifest"].get("api_budget_usd") == 0
            and seed["manifest"].get("api_cost_usd") == 0
            and seed["manifest"].get("provider") == "groq"
            and seed["manifest"].get("provider_plan") == "free"
            and seed["manifest"].get("model") == "openai/gpt-oss-120b"
        )

    seed_row = seed["row"] if seed and seed_match else None
    new_rows = [
        row
        for row in rows
        if not (seed_row and row["question_id"] == "SEM-01" and row["variant"] == "A")
    ]
    seed_usage = int(((seed_row or {}).get("usage") or {}).get("total_tokens") or 0)
    max_reservation = max((row["request_reservation_tokens"] for row in new_rows), default=0)
    session_reservation = sum(row["request_reservation_tokens"] for row in new_rows) + seed_usage
    reasons = []
    if expected_corpus != before["corpus_fingerprint"] or expected_corpus != after["corpus_fingerprint"]:
        reasons.append("runtime corpus fingerprint differs from the approved new manifest")
    if (
        before["vector_index_metadata_checksum"] != expected_vector_checksum
        or after["vector_index_metadata_checksum"] != expected_vector_checksum
    ):
        reasons.append("vector-index metadata checksum differs from the approved manifest")
    if before["corpus_fingerprint"] != after["corpus_fingerprint"]:
        reasons.append("corpus changed during prompt preflight")
    if before["vector_index_metadata_checksum"] != after["vector_index_metadata_checksum"]:
        reasons.append("vector-index metadata changed during prompt preflight")
    if before_writers or after_writers:
        reasons.append("PostgreSQL writer transaction detected")
    if seed_error:
        reasons.append(seed_error)
    elif not seed_match:
        reasons.append("historical SEM-01/A prompt hash or free-tier provenance does not match")
    if max_reservation > 8000:
        reasons.append("a request reservation exceeds the verified 8000 TPM limit")
    if session_reservation > MAX_LOCAL_SESSION_TOKEN_BUDGET:
        reasons.append("estimated reservation total exceeds the approved local session budget")

    output = {
        "schema_version": 1,
        "status": "READY" if not reasons else "BLOCKED",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "corpus_fingerprint": expected_corpus,
        "vector_index_metadata_checksum": expected_vector_checksum,
        "fingerprint_before": before,
        "fingerprint_after": after,
        "active_postgres_writers_before": before_writers,
        "active_postgres_writers_after": after_writers,
        "generation_requests_made": 0,
        "seed": {
            "question_id": "SEM-01",
            "variant": "A",
            "source_run_id": (seed["manifest"].get("run_id") if seed else None),
            "source_results_sha256": (seed["results_sha256"] if seed else None),
            "source_row_sha256": (seed["row_sha256"] if seed else None),
            "prompt_hash_matches": seed_match,
            "provider_reported_total_tokens": seed_usage,
        },
        "tokenizer": {
            "encoding": "o200k_base",
            "max_prompt_input_tokens": MAX_PROMPT_INPUT_TOKENS,
            "completion_cap_tokens": MAX_COMPLETION_TOKENS,
        },
        "planned_rows": len(rows),
        "new_generation_requests": len(new_rows),
        "maximum_request_reservation_tokens": max_reservation,
        "estimated_session_reservation_tokens": session_reservation,
        "local_session_token_budget": MAX_LOCAL_SESSION_TOKEN_BUDGET,
        "unknown_account_tpd_preserved_as_null": True,
        "rows": rows,
        "blockers": reasons,
    }
    destination = Path(
        os.environ.get(
            "PILOT_PREFLIGHT_OUTPUT_PATH",
            str(OUTPUT_DIR / "TOKEN-BUDGET-PREFLIGHT-capped.json"),
        )
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key != "rows"}, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())

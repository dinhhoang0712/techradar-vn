"""Bounded, research-only EXP-03 development pilot.

Runs one HUMAN_REVIEWED question from each development category through A-F variants.
It writes sanitized answers and branch/count metadata, never raw retrieved text.
The pilot is not quality-scored and cannot substitute for the held-out benchmark.
"""

from __future__ import annotations

import asyncio
import json
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, "/app")

from app.config import get_settings
from app.core import pipeline

HERE = Path(__file__).resolve().parent
DEV_SET = HERE.parent / "EXP-02" / "development_set.jsonl"
SEED = 20261203
MAX_OUTPUT_TOKENS = 256
REPEAT_LIMIT = 1

VARIANTS = [
    {"name": "A", "selector": True, "vector": True, "graph": False, "sql": False, "expansion": False, "unified_rerank": False},
    {"name": "B", "selector": True, "vector": False, "graph": True, "sql": False, "expansion": False, "unified_rerank": False},
    {"name": "C", "selector": False, "vector": True, "graph": True, "sql": True, "expansion": False, "unified_rerank": False},
    {"name": "D", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": False, "unified_rerank": False},
    {"name": "E", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": True, "unified_rerank": False},
    {"name": "F", "selector": True, "vector": True, "graph": "selector", "sql": "selector", "expansion": True, "unified_rerank": True},
]


def _sanitize(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", text)
    return re.sub(r"(?<!\w)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\w)", "[REDACTED_PHONE]", text)


def _read_candidates() -> list[dict]:
    rows = [json.loads(line) for line in DEV_SET.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_category: dict[str, dict] = {}
    for row in rows:
        if row.get("review_status") == "HUMAN_REVIEWED":
            by_category.setdefault(row["category"], row)
    if len(by_category) != 6:
        missing = sorted(
            {
                row["category"]
                for row in rows
                if row.get("category") not in by_category
            }
        )
        raise RuntimeError(
            "Pilot requires one HUMAN_REVIEWED development question in each of "
            f"six categories; missing: {', '.join(missing)}."
        )
    return list(by_category.values())


async def main() -> None:
    settings = get_settings()
    candidates = _read_candidates()
    provider = settings.llm_provider.strip().lower()
    if provider not in {"openai", "groq"} or not settings.llm_api_key:
        raise RuntimeError(
            "Pilot requires LLM_PROVIDER=openai or groq and a shared LLM_API_KEY."
        )

    # Use the shared provider/model/key, but keep each provider run in a separate artifact.
    from openai import OpenAI

    client_options = {"api_key": settings.llm_api_key}
    if provider == "groq":
        client_options["base_url"] = "https://api.groq.com/openai/v1"
    client_options["max_retries"] = 0
    client = OpenAI(**client_options)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = HERE / f"pilot-results-{provider}-{run_id}.jsonl"
    manifest_path = HERE / f"pilot-run-manifest-{provider}-{run_id}.json"
    original = {
        "vector_search": pipeline.vector_search,
        "graph_search": pipeline.graph_search,
        "sql_analytics_search": pipeline.sql_analytics_search,
        "expand_subgraph": pipeline.expand_subgraph,
        "rerank": pipeline.rerank,
        "rerank_context": pipeline.rerank_context,
        "select_strategy": pipeline.select_strategy,
    }
    randomizer = random.Random(SEED)
    run_order = []
    for question in candidates:
        variants = VARIANTS.copy()
        randomizer.shuffle(variants)
        run_order.extend((question, variant) for variant in variants)

    with output_path.open("w", encoding="utf-8") as output:
        for question, variant in run_order:
            settings.strategy_selector_enabled = variant["selector"]
            settings.graph_expansion_enabled = variant["expansion"]
            settings.unified_rerank_enabled = variant["unified_rerank"]
            calls: dict[str, list[dict[str, Any]]] = {
                "vector": [], "graph": [], "sql": [], "expansion": [], "rerank": []
            }
            selected: dict[str, Any] = {}
            if variant["name"] == "C":
                # The legacy path always calls vector and graph retrieval and may call SQL
                # for extracted technology entities; it does not invoke the adaptive selector.
                selected.update(
                    use_vector=True,
                    use_graph=True,
                    use_sql_analytics=True,
                    graph_expansion_depth=0,
                    matched_signals={},
                )
            token_use: dict[str, int | None] = {"input_tokens": None, "output_tokens": None}

            async def branch(name: str, fn, enabled: bool, *args, **kwargs):
                if not enabled:
                    calls[name].append({"executed": False, "count": 0, "latency_ms": 0.0})
                    return [] if name != "graph" else {
                        "entities": [], "job_titles": [], "jobs": [], "companies": [], "related_tech": []
                    }
                started = time.perf_counter()
                value = await fn(*args, **kwargs)
                elapsed = (time.perf_counter() - started) * 1000
                if name == "graph" and isinstance(value, dict):
                    count = sum(
                        len(value.get(key) or [])
                        for key in ("jobs", "companies", "related_tech")
                    )
                else:
                    count = len(value) if isinstance(value, (list, tuple, dict)) else 0
                calls[name].append({"executed": True, "count": count, "latency_ms": round(elapsed, 3)})
                return value

            async def vector_fn(*args, **kwargs):
                return await branch("vector", original["vector_search"], bool(variant["vector"]), *args, **kwargs)

            async def graph_fn(*args, **kwargs):
                return await branch("graph", original["graph_search"], bool(selected.get("use_graph")), *args, **kwargs)

            async def sql_fn(*args, **kwargs):
                return await branch("sql", original["sql_analytics_search"], bool(selected.get("use_sql_analytics")), *args, **kwargs)

            async def expansion_fn(*args, **kwargs):
                return await branch(
                    "expansion", original["expand_subgraph"],
                    bool(variant["expansion"] and selected.get("graph_expansion_depth", 0)),
                    *args, **kwargs,
                )

            def rerank_fn(*args, **kwargs):
                started = time.perf_counter()
                result = original["rerank"](*args, **kwargs)
                calls["rerank"].append({"executed": True, "count": len(result), "latency_ms": round((time.perf_counter() - started) * 1000, 3)})
                return result

            def rerank_context_fn(*args, **kwargs):
                if not variant["unified_rerank"]:
                    return {
                        "articles": [], "jobs": [], "companies": [], "analytics": []
                    }
                started = time.perf_counter()
                result = original["rerank_context"](*args, **kwargs)
                calls["rerank"].append({"executed": True, "count": sum(len(v) for v in result.values()), "latency_ms": round((time.perf_counter() - started) * 1000, 3)})
                return result

            def selector(query, extracted):
                strategy = original["select_strategy"](query, extracted)
                if variant["name"] == "A":
                    strategy.use_graph = False
                    strategy.use_sql_analytics = False
                    strategy.graph_expansion_depth = 0
                elif variant["name"] == "B":
                    strategy.use_graph = True
                    strategy.use_sql_analytics = False
                    strategy.graph_expansion_depth = 0
                selected.update(
                    use_vector=bool(variant["vector"]),
                    use_graph=bool(strategy.use_graph),
                    use_sql_analytics=bool(strategy.use_sql_analytics),
                    graph_expansion_depth=(
                        strategy.graph_expansion_depth if variant["expansion"] else 0
                    ),
                    matched_signals=strategy.matched_signals,
                )
                return strategy

            async def generate(messages):
                response = await asyncio.to_thread(
                    client.chat.completions.create,
                    model=settings.llm_model,
                    messages=messages,
                    max_completion_tokens=MAX_OUTPUT_TOKENS,
                )
                token_use["input_tokens"] = getattr(response.usage, "prompt_tokens", None)
                token_use["output_tokens"] = getattr(response.usage, "completion_tokens", None)
                return _sanitize(response.choices[0].message.content or "")

            pipeline.vector_search = vector_fn
            pipeline.graph_search = graph_fn
            pipeline.sql_analytics_search = sql_fn
            pipeline.expand_subgraph = expansion_fn
            pipeline.rerank = rerank_fn
            pipeline.rerank_context = rerank_context_fn
            pipeline.select_strategy = selector
            pipeline.generate = generate

            start = time.perf_counter()
            try:
                result = await pipeline.answer(question["question"])
                status = "SUCCESS"
                generated = _sanitize(result.get("answer", ""))
                sources = result.get("sources", [])
                source_ids = [
                    source.get("id") or source.get("article_id") or source.get("job_id")
                    for source in sources
                    if isinstance(source, dict)
                ]
                source_ids = [str(source_id) for source_id in source_ids if source_id is not None]
            except Exception as exc:  # preserve engineering failures as pilot records
                status = "ERROR"
                generated = ""
                source_ids = []
                error_type = type(exc).__name__
                error_message = _sanitize(str(exc))[:500]
            else:
                error_type = None
                error_message = None

            row = {
                "provider": provider,
                "model": settings.llm_model,
                "variant": variant["name"],
                "variant_config": variant,
                "repeat_id": 1,
                "question_id": question["question_id"],
                "category": question["category"],
                "question": question["question"],
                "expected_answer": None,
                "ground_truth_status": question["review_status"],
                "generated_answer": generated,
                "source_ids": source_ids,
                "selected_branches": selected,
                "executed_branches": [
                    name for name, entries in calls.items()
                    if any(entry.get("executed") for entry in entries)
                ],
                "successful_branches": [
                    name for name, entries in calls.items()
                    if any(entry.get("executed") and not entry.get("error") for entry in entries)
                ],
                "branch_result_counts": calls,
                "input_tokens": token_use["input_tokens"],
                "output_tokens": token_use["output_tokens"],
                "total_latency_ms": round((time.perf_counter() - start) * 1000, 3),
                "error_type": error_type,
                "error_message": error_message,
                "status": status,
                "abstained": generated.strip() == "Tôi không tìm thấy thông tin liên quan trong dữ liệu hiện có.",
                "source_citations": source_ids,
                "quality_evaluation": "NOT_SCORED_PILOT_ONLY",
                "retrieved_text_exported": False,
                "max_output_tokens": MAX_OUTPUT_TOKENS,
                "retry_limit": REPEAT_LIMIT,
            }
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
            output.flush()

            for key, value in original.items():
                setattr(pipeline, key, value)

    rows = [json.loads(line) for line in output_path.read_text(encoding="utf-8").splitlines() if line]
    manifest = {
        "schema_version": 1,
        "run_id": run_id,
        "status": "COMPLETED" if len(rows) == len(run_order) else "PARTIAL",
        "provider": provider,
        "model": settings.llm_model,
        "planned_questions": len(candidates),
        "planned_variants": len(VARIANTS),
        "planned_rows": len(run_order),
        "completed_rows": len(rows),
        "successful_rows": sum(row["status"] == "SUCCESS" for row in rows),
        "error_rows": sum(row["status"] == "ERROR" for row in rows),
        "input_tokens_reported": sum(row.get("input_tokens") or 0 for row in rows),
        "output_tokens_reported": sum(row.get("output_tokens") or 0 for row in rows),
        "ground_truth_state": "HUMAN_REVIEWED",
        "quality_scored": False,
        "retrieved_context_text_exported": False,
        "result_file": output_path.name,
        "dollar_cost": "UNKNOWN",
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    asyncio.run(main())

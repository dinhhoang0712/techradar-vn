"""Groq Free Plan-only research pilot adapter.

Must be run from the AI RAG container. Safety gates run before the OpenAI SDK
client is created. This script never uses a paid fallback or retries requests.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "services" / "ai-rag-core"))
sys.path.insert(0, str(HERE))

from runner_core import (  # noqa: E402
    MODEL,
    QuotaTracker,
    ProviderError,
    ProviderResponse,
    VARIANTS,
    fingerprint_inputs,
    load_jsonl,
    run_rows,
    sha256_json,
    validate_account_config,
    validate_ground_truth,
)

RATE_CONFIG_PATH = HERE / "RATE-LIMIT-CONFIG.json"
GROUND_TRUTH_PATH = HERE / "PILOT-GROUND-TRUTH.jsonl"
RESULT_PATH = HERE / "pilot-results-groq-v2.jsonl"
RUN_MANIFEST_PATH = HERE / "pilot-run-manifest-groq-v2.json"


def _runtime_config(raw: dict[str, Any]) -> dict[str, Any]:
    effective = raw.get("account_effective_limits") or {}
    return {
        "provider": raw.get("provider"),
        "model": raw.get("model"),
        "api_budget_usd": raw.get("api_budget_usd"),
        "concurrency": raw.get("scheduler", {}).get("concurrency"),
        "automatic_retries": 0,
        "model_switching": False,
        "paid_fallback": False,
        "plan_confirmed": effective.get("plan_confirmed") is True,
        "limits_page_verified": effective.get("limits_page_verified") is True,
        "model_available": raw.get("model_availability_confirmed") is True,
        "zero_cost_confirmed": raw.get("zero_cost_confirmed") is True,
        "pilot_approved": raw.get("pilot_approved") is True,
        "api_calls_enabled": raw.get("api_calls_enabled") is True,
        "limits": {
            "rpm": effective.get("rpm"),
            "rpd": effective.get("rpd"),
            "tpm": effective.get("tpm"),
            "tpd": effective.get("tpd"),
            "remaining_requests": effective.get("remaining_requests"),
            "remaining_tpm": effective.get("remaining_tpm"),
            "remaining_tpd": effective.get("remaining_tpd"),
        },
    }


def _build_retriever():
    from app.config import get_settings
    from app.core.context_ranker import rerank_context
    from app.core.entity_extractor import extract_query_entities
    from app.core.prompt_builder import build_messages
    from app.core.reranker import rerank
    from app.core.retriever import vector_search
    from app.core.retriever_graph import graph_search
    from app.core.retriever_graph_expand import expand_subgraph
    from app.core.retriever_sql import sql_analytics_search
    from app.core.strategy_selector import select_strategy

    settings = get_settings()

    async def retrieve(candidate: dict[str, Any], variant: dict[str, Any]) -> dict[str, Any]:
        query = candidate["question"]
        extracted = await asyncio.to_thread(extract_query_entities, query)
        adaptive = None
        if variant["name"] in {"D", "E", "F"}:
            strategy = await asyncio.to_thread(select_strategy, query, extracted)
            adaptive = {
                "use_graph": strategy.use_graph,
                "use_sql_analytics": strategy.use_sql_analytics,
                "graph_expansion_depth": strategy.graph_expansion_depth,
                "tech_names": strategy.tech_names,
                "company_names": strategy.company_names,
            }
        if variant["name"] == "C":
            adaptive = {
                "use_graph": True,
                "use_sql_analytics": True,
                "graph_expansion_depth": 0,
                "tech_names": extracted.get("technologies", []),
                "company_names": extracted.get("companies", []),
            }
        from runner_core import selected_branches

        selected = selected_branches(variant, adaptive)
        tech_names = (adaptive or {}).get("tech_names") or extracted.get("technologies", [])
        company_names = (adaptive or {}).get("company_names") or extracted.get("companies", [])
        branches: dict[str, list[Any]] = {}
        graph_data: dict[str, Any] = {
            "entities": [],
            "job_titles": [],
            "jobs": [],
            "companies": [],
            "related_tech": [],
        }
        if selected["vector"]:
            branches["vector"] = await vector_search(query, top_k=5)
        if selected["graph"]:
            graph_data = await graph_search(query, extracted=extracted)
            branches["graph"] = graph_data.get("jobs", []) + graph_data.get("companies", [])
        if selected["sql"]:
            branches["sql"] = await sql_analytics_search(
                tech_names,
                months=settings.sql_analytics_months,
            )
        expansion = []
        if selected["expansion"]:
            expansion = await expand_subgraph(
                tech_names,
                company_names,
                depth=min(int((adaptive or {}).get("graph_expansion_depth", 1)), settings.graph_max_hops),
            )
            branches["expansion"] = expansion
        articles = branches.get("vector", [])
        if selected["unified_rerank"]:
            ranked = await asyncio.to_thread(
                rerank_context,
                query,
                articles,
                graph_data.get("jobs", []),
                graph_data.get("companies", []),
                branches.get("sql", []),
                settings,
            )
            articles = ranked["articles"]
            graph_data["jobs"] = ranked["jobs"]
            graph_data["companies"] = ranked["companies"]
            branches["sql"] = ranked["analytics"]
            branches["unified_rerank"] = ranked["articles"]
        else:
            articles = await asyncio.to_thread(rerank, query, articles, settings.rerank_top_k) if articles else []
            if selected["vector"]:
                branches["rerank"] = articles
        messages = build_messages(
            query,
            articles,
            graph_data,
            sql_data=branches.get("sql", []),
            subgraph_triples=expansion,
        )
        safe_contexts = [item.get("content", "") for item in articles if isinstance(item, dict)]
        source_ids = [
            str(item.get("id") or item.get("article_id") or item.get("job_id"))
            for item in articles
            if isinstance(item, dict) and (item.get("id") or item.get("article_id") or item.get("job_id"))
        ]
        for kind in ("jobs", "companies"):
            for item in graph_data.get(kind, []) or []:
                if isinstance(item, dict):
                    evidence_id = item.get("id") or item.get("job_id") or item.get("company_id")
                    if evidence_id:
                        source_ids.append(str(evidence_id))
        return {
            "messages": messages,
            "contexts": safe_contexts,
            "branches": branches,
            "successful_branches": list(branches),
            "selected_branches": selected,
            "retrieved_evidence_ids": sorted(set(source_ids)),
        }

    return retrieve


def main() -> None:
    raw = json.loads(RATE_CONFIG_PATH.read_text(encoding="utf-8"))
    account_config = _runtime_config(raw)
    validate_account_config(account_config)
    candidates = load_jsonl(GROUND_TRUTH_PATH)
    validate_ground_truth(candidates)

    # Credentials are read only after all non-secret preflight gates pass.
    from app.config import get_settings
    from openai import OpenAI

    settings = get_settings()
    if settings.llm_provider.strip().lower() != "groq" or settings.llm_model != MODEL:
        raise RuntimeError("Root .env provider/model does not exactly match the approved Groq configuration.")
    if not settings.llm_api_key:
        raise RuntimeError("GROQ credential is absent from ignored local .env.")
    client = OpenAI(
        api_key=settings.llm_api_key,
        base_url="https://api.groq.com/openai/v1",
        max_retries=0,
    )

    def generate(messages: list[dict[str, str]], token_cap: int) -> ProviderResponse:
        try:
            raw_response = client.chat.completions.with_raw_response.create(
                model=MODEL,
                messages=messages,
                max_completion_tokens=token_cap,
                reasoning_effort="low",
            )
        except Exception as exc:
            response = getattr(exc, "response", None)
            headers = dict(getattr(response, "headers", {}) or {})
            status_code = int(getattr(response, "status_code", 0) or 0)
            raise ProviderError(status_code, type(exc).__name__, headers) from None
        completion = raw_response.parse()
        choice = completion.choices[0]
        usage = completion.usage
        details = getattr(usage, "completion_tokens_details", None) if usage else None
        usage_fields = {
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
            "total_tokens": getattr(usage, "total_tokens", None),
            "reasoning_tokens": getattr(details, "reasoning_tokens", None),
        }
        return ProviderResponse(
            content=choice.message.content,
            finish_reason=choice.finish_reason,
            usage=usage_fields,
            headers=dict(raw_response.headers),
            reasoning_effort="low",
        )

    corpus_manifest = json.loads((HERE / "CORPUS-MANIFEST.json").read_text(encoding="utf-8"))
    corpus_fingerprint, config_fingerprint = fingerprint_inputs(corpus_manifest, VARIANTS)
    prompt_source = ROOT / "services" / "ai-rag-core" / "app" / "core" / "prompt_builder.py"
    runner_source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    prompt_hash = hashlib.sha256(prompt_source.read_bytes()).hexdigest()
    config_fingerprint = sha256_json(
        {
            "base": config_fingerprint,
            "runner_sha256": runner_source_hash,
            "prompt_builder_sha256": prompt_hash,
            "variant_configs": json.loads((HERE / "VARIANT-CONFIGS.json").read_text(encoding="utf-8")),
        }
    )
    limits = account_config["limits"]
    quota = QuotaTracker(limits)
    run_rows(
        candidates=candidates,
        account_config=account_config,
        corpus_fingerprint=corpus_fingerprint,
        config_fingerprint=config_fingerprint,
        result_path=RESULT_PATH,
        manifest_path=RUN_MANIFEST_PATH,
        quota=quota,
        retrieve=_build_retriever(),
        generate=generate,
    )


if __name__ == "__main__":
    main()

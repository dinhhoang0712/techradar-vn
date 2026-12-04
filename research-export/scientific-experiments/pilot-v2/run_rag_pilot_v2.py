"""Groq Free Plan-only research pilot adapter.

Must be run from the AI RAG container. Safety gates run before the OpenAI SDK
client is created. This script never uses a paid fallback or retries requests.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import time
import inspect
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AI_RAG_SOURCE_ROOT = ROOT / "services" / "ai-rag-core"
if not (AI_RAG_SOURCE_ROOT / "app" / "core" / "prompt_builder.py").is_file():
    AI_RAG_SOURCE_ROOT = ROOT
sys.path.insert(0, str(AI_RAG_SOURCE_ROOT))
sys.path.insert(0, str(HERE))

from runner_core import (  # noqa: E402
    MAX_PROMPT_INPUT_TOKENS,
    MODEL,
    QuotaTracker,
    ProviderError,
    ProviderResponse,
    StopRun,
    VARIANTS,
    estimate_prompt_input_tokens,
    fingerprint_inputs,
    load_jsonl,
    run_rows,
    sha256_json,
    sanitize,
    _run_rows_async,
    validate_account_config,
    validate_ground_truth,
)
from fingerprint_corpus import PG_COMPONENTS

OUTPUT_DIR = Path(os.environ.get("PILOT_OUTPUT_DIR", str(HERE))).resolve()
RATE_CONFIG_PATH = Path(
    os.environ.get("PILOT_RATE_CONFIG_PATH", str(HERE / "RATE-LIMIT-CONFIG.json"))
).resolve()
GROUND_TRUTH_PATH = Path(
    os.environ.get("PILOT_GROUND_TRUTH_PATH", str(HERE / "PILOT-GROUND-TRUTH-REVISION.jsonl"))
).resolve()
CORPUS_MANIFEST_PATH = Path(
    os.environ.get("PILOT_CORPUS_MANIFEST_PATH", str(HERE / "CORPUS-MANIFEST.json"))
).resolve()
CORPUS_CHECKSUMS_PATH = Path(
    os.environ.get("PILOT_CORPUS_CHECKSUMS_PATH", str(HERE / "CORPUS-CHECKSUMS.json"))
).resolve()
SEED_RESULT_PATH = (
    Path(os.environ["PILOT_SEED_RESULT_PATH"]).resolve()
    if os.environ.get("PILOT_SEED_RESULT_PATH")
    else None
)
SEED_MANIFEST_PATH = (
    Path(os.environ["PILOT_SEED_MANIFEST_PATH"]).resolve()
    if os.environ.get("PILOT_SEED_MANIFEST_PATH")
    else None
)
RESULT_PATH = OUTPUT_DIR / os.environ.get("PILOT_RESULT_FILENAME", "pilot-results-groq-v2.jsonl")
RUN_MANIFEST_PATH = OUTPUT_DIR / os.environ.get(
    "PILOT_MANIFEST_FILENAME", "pilot-run-manifest-groq-v2.json"
)

NEO4J_FINGERPRINT_QUERIES = (
    ("neo4j_articles", "MATCH (a:Article) RETURN a.id AS id,a.title AS title,a.content AS content,a.url AS url,a.source_url AS source_url,a.source_platform AS source_platform,a.published_date AS published_date ORDER BY id"),
    ("neo4j_article_embeddings", "MATCH (a:Article) WHERE a.embedding IS NOT NULL RETURN a.id AS id,a.embedding AS embedding ORDER BY id"),
    ("neo4j_jobs", "MATCH (j:Job) RETURN j.id AS id,properties(j) AS properties ORDER BY id"),
    ("neo4j_companies", "MATCH (c:Company) RETURN c.id AS id,properties(c) AS properties ORDER BY id"),
    ("neo4j_relationships", "MATCH (s)-[r]->(t) WHERE (s:Article OR s:Job OR s:Company OR s:Technology OR s:Skill OR s:Location OR s:Cluster) AND (t:Article OR t:Job OR t:Company OR t:Technology OR t:Skill OR t:Location OR t:Cluster) RETURN labels(s) AS source_labels,coalesce(s.id,s.name) AS source_id,type(r) AS relationship,properties(r) AS relationship_properties,labels(t) AS target_labels,coalesce(t.id,t.name) AS target_id ORDER BY relationship,source_id,target_id"),
    ("neo4j_vector_index_metadata", "SHOW INDEXES YIELD name,type,entityType,labelsOrTypes,properties,options,state RETURN name,type,entityType,labelsOrTypes,properties,options,state ORDER BY name"),
)


async def _runtime_corpus_fingerprint() -> dict[str, str]:
    """Hash current read-only SQL and graph contents using the corpus manifest schema."""
    from app.db.neo4j_client import get_driver
    from app.db.postgres_client import get_session_factory
    from neo4j import READ_ACCESS
    from sqlalchemy import text

    components: dict[str, dict[str, Any]] = {}
    async with get_session_factory()() as session:
        async with session.begin():
            await session.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
            for name, select_sql in PG_COMPONENTS.items():
                digest = hashlib.sha256()
                count = 0
                result = await session.stream(text(f"SELECT to_jsonb(x)::text AS row_json FROM ({select_sql}) AS x"))
                async for record in result:
                    digest.update(str(record.row_json).encode("utf-8"))
                    digest.update(b"\n")
                    count += 1
                components[name] = {"row_count": count, "sha256": digest.hexdigest()}
    driver = await get_driver()
    async with driver.session(default_access_mode=READ_ACCESS, fetch_size=100) as session:
        tx = await session.begin_transaction()
        try:
            for name, query in NEO4J_FINGERPRINT_QUERIES:
                digest = hashlib.sha256()
                count = 0
                result = await tx.run(query)
                async for record in result:
                    encoded = json.dumps(
                        record.data(), ensure_ascii=False, sort_keys=True,
                        separators=(",", ":"), default=str,
                    ).encode("utf-8")
                    digest.update(encoded)
                    digest.update(b"\n")
                    count += 1
                components[name] = {"row_count": count, "sha256": digest.hexdigest()}
            await tx.rollback()
        finally:
            await tx.close()
    corpus_components = {
        name: value
        for name, value in components.items()
        if name != "neo4j_vector_index_metadata"
    }
    return {
        "corpus_fingerprint": sha256_json(corpus_components),
        "vector_index_metadata_checksum": components["neo4j_vector_index_metadata"]["sha256"],
    }


def _runtime_config(raw: dict[str, Any]) -> dict[str, Any]:
    effective = raw.get("account_effective_limits") or {}
    return {
        "provider": raw.get("provider"),
        "model": raw.get("model"),
        "api_budget_usd": raw.get("api_budget_usd"),
        "concurrency": raw.get("concurrency"),
        "automatic_retries": 0,
        "model_switching": False,
        "paid_fallback": False,
        "plan_confirmed": effective.get("plan_confirmed") is True,
        "limits_page_verified": effective.get("limits_page_verified") is True,
        "model_available": raw.get("model_availability_confirmed") is True,
        "zero_cost_confirmed": raw.get("zero_cost_confirmed") is True,
        "pilot_approved": raw.get("pilot_approved") is True,
        "api_calls_enabled": raw.get("api_calls_enabled") is True,
        "quota_mode": raw.get("quota_mode"),
        "limits": {
            "rpm": effective.get("local_rpm_ceiling")
            if raw.get("quota_mode") == "conservative_pilot"
            else effective.get("rpm"),
            "rpd": effective.get("rpd"),
            "tpm": effective.get("tpm"),
            "tpd": effective.get("tpd"),
            "remaining_requests": effective.get("remaining_requests"),
            "remaining_tpm": effective.get("remaining_tpm"),
            "remaining_tpd": effective.get("remaining_tpd"),
            "local_session_token_budget": effective.get("local_session_token_budget"),
        },
        "max_prompt_input_tokens": raw.get("prompt_input_token_cap"),
    }


def _build_retriever(dependencies: dict[str, Any] | None = None):
    if dependencies is None:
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

        dependencies = {
            "settings": get_settings(),
            "rerank_context": rerank_context,
            "extract_query_entities": extract_query_entities,
            "build_messages": build_messages,
            "rerank": rerank,
            "vector_search": vector_search,
            "graph_search": graph_search,
            "expand_subgraph": expand_subgraph,
            "sql_analytics_search": sql_analytics_search,
            "select_strategy": select_strategy,
        }
    settings = dependencies["settings"]

    async def call(name: str, *args: Any, threaded: bool = False, **kwargs: Any) -> Any:
        fn = dependencies[name]
        if inspect.iscoroutinefunction(fn):
            return await fn(*args, **kwargs)
        if threaded:
            value = await asyncio.to_thread(fn, *args, **kwargs)
        else:
            value = fn(*args, **kwargs)
        return await value if inspect.isawaitable(value) else value

    def safe_messages(messages: list[dict[str, Any]]) -> list[dict[str, str]]:
        return [
            {
                "role": str(message.get("role", "user")),
                "content": sanitize(str(message.get("content", ""))),
            }
            for message in messages
        ]

    def context_record_reference(item: Any) -> dict[str, str]:
        fields = (
            "id",
            "article_id",
            "job_id",
            "company_id",
            "technology_name",
            "related_tech",
        )
        reference = {}
        if isinstance(item, dict):
            identifier = next((item[field] for field in fields if item.get(field)), None)
            if identifier is not None:
                reference["id"] = sanitize(str(identifier))[:200]
        encoded = json.dumps(
            item,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            default=str,
        ).encode("utf-8")
        reference["record_sha256"] = hashlib.sha256(encoded).hexdigest()
        return reference

    async def retrieve(candidate: dict[str, Any], variant: dict[str, Any]) -> dict[str, Any]:
        stage_latencies: dict[str, float] = {}

        async def measured(stage: str, name: str, *args: Any, threaded: bool = False, **kwargs: Any) -> Any:
            started = time.perf_counter()
            result = await call(name, *args, threaded=threaded, **kwargs)
            stage_latencies[stage] = stage_latencies.get(stage, 0.0) + time.perf_counter() - started
            return result

        query = candidate["question"]
        extracted = await measured("entity_extraction", "extract_query_entities", query, threaded=True)
        adaptive = None
        if variant["name"] in {"D", "E", "F"}:
            strategy = await measured("strategy_selection", "select_strategy", query, extracted, threaded=True)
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
            branches["vector"] = await measured("vector", "vector_search", query, top_k=5)
        if selected["graph"]:
            graph_data = await measured("graph", "graph_search", query, extracted=extracted)
            branches["graph"] = graph_data.get("jobs", []) + graph_data.get("companies", [])
        if selected["sql"]:
            branches["sql"] = await measured(
                "sql",
                "sql_analytics_search",
                tech_names,
                months=settings.sql_analytics_months,
            )
        expansion = []
        if selected["expansion"]:
            expansion = await measured(
                "expansion",
                "expand_subgraph",
                tech_names,
                company_names,
                depth=min(int((adaptive or {}).get("graph_expansion_depth", 1)), settings.graph_max_hops),
            )
            branches["expansion"] = expansion
        articles = branches.get("vector", [])
        if selected["unified_rerank"]:
            ranked = await measured(
                "rerank",
                "rerank_context",
                query,
                articles,
                graph_data.get("jobs", []),
                graph_data.get("companies", []),
                branches.get("sql", []),
                settings,
                threaded=True,
            )
            articles = ranked["articles"]
            graph_data["jobs"] = ranked["jobs"]
            graph_data["companies"] = ranked["companies"]
            branches["sql"] = ranked["analytics"]
            branches["unified_rerank"] = ranked["articles"]
        else:
            if articles:
                articles = await measured(
                    "rerank", "rerank", query, articles, settings.rerank_top_k, threaded=True
                )
            if selected["vector"]:
                branches["rerank"] = articles
        prompt_articles = list(articles)
        prompt_graph_data = dict(graph_data)
        for key in ("jobs", "companies", "related_tech"):
            prompt_graph_data[key] = list(graph_data.get(key, []) or [])
        prompt_sql_data = list(branches.get("sql", []) or [])
        prompt_expansion = list(expansion)

        async def build_prompt() -> list[dict[str, Any]]:
            return await measured(
                "prompt_build",
                "build_messages",
                query,
                prompt_articles,
                prompt_graph_data,
                sql_data=prompt_sql_data,
                subgraph_triples=prompt_expansion,
                threaded=True,
            )

        messages = await build_prompt()
        original_prompt_input_tokens = estimate_prompt_input_tokens(safe_messages(messages))
        current_prompt_input_tokens = original_prompt_input_tokens
        dropped_context = {
            "expansion_triples": 0,
            "graph_jobs": 0,
            "graph_companies": 0,
            "related_technologies": 0,
            "analytics_rows": 0,
            "vector_articles": 0,
        }
        dropped_context_records = {name: [] for name in dropped_context}
        removable_contexts = (
            ("expansion_triples", prompt_expansion),
            ("graph_jobs", prompt_graph_data["jobs"]),
            ("graph_companies", prompt_graph_data["companies"]),
            ("related_technologies", prompt_graph_data["related_tech"]),
            ("analytics_rows", prompt_sql_data),
            ("vector_articles", prompt_articles),
        )
        while current_prompt_input_tokens > MAX_PROMPT_INPUT_TOKENS:
            for context_name, context_items in removable_contexts:
                if context_items:
                    removed_item = context_items.pop()
                    dropped_context[context_name] += 1
                    dropped_context_records[context_name].append(
                        context_record_reference(removed_item)
                    )
                    break
            else:
                raise StopRun(
                    "The fixed system prompt, question, and instructions exceed the approved prompt-token cap."
                )
            messages = await build_prompt()
            current_prompt_input_tokens = estimate_prompt_input_tokens(safe_messages(messages))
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
        prompt_source_ids = []
        for items in (
            prompt_articles,
            prompt_graph_data["jobs"],
            prompt_graph_data["companies"],
        ):
            for item in items:
                if isinstance(item, dict):
                    evidence_id = item.get("id") or item.get("article_id") or item.get("job_id") or item.get("company_id")
                    if evidence_id:
                        prompt_source_ids.append(str(evidence_id))
        return {
            "messages": messages,
            "contexts": safe_contexts,
            "branches": branches,
            "successful_branches": list(branches),
            "selected_branches": selected,
            "retrieved_evidence_ids": sorted(set(source_ids)),
            "prompt_evidence_ids": sorted(set(prompt_source_ids)),
            "context_truncation": {
                "applied": any(dropped_context.values()),
                "max_prompt_input_tokens": MAX_PROMPT_INPUT_TOKENS,
                "estimated_prompt_input_tokens_before": original_prompt_input_tokens,
                "estimated_prompt_input_tokens_after": current_prompt_input_tokens,
                "dropped_context_counts": dropped_context,
                "dropped_context_records": dropped_context_records,
            },
            "stage_latencies_seconds": stage_latencies,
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

    corpus_manifest = json.loads(CORPUS_MANIFEST_PATH.read_text(encoding="utf-8"))
    corpus_checksums = json.loads(CORPUS_CHECKSUMS_PATH.read_text(encoding="utf-8"))
    corpus_fingerprint, config_fingerprint = fingerprint_inputs(corpus_manifest, VARIANTS)
    source_paths = [
        Path(__file__),
        Path(__file__).with_name("runner_core.py"),
        AI_RAG_SOURCE_ROOT / "app/core/prompt_builder.py",
        AI_RAG_SOURCE_ROOT / "app/prompts/system_prompt.txt",
        AI_RAG_SOURCE_ROOT / "app/prompts/rag_template.txt",
        AI_RAG_SOURCE_ROOT / "app/core/retriever.py",
        AI_RAG_SOURCE_ROOT / "app/core/retriever_graph.py",
        AI_RAG_SOURCE_ROOT / "app/core/retriever_sql.py",
        AI_RAG_SOURCE_ROOT / "app/core/retriever_graph_expand.py",
        AI_RAG_SOURCE_ROOT / "app/core/context_ranker.py",
        AI_RAG_SOURCE_ROOT / "app/core/reranker.py",
        AI_RAG_SOURCE_ROOT / "app/core/strategy_selector.py",
        AI_RAG_SOURCE_ROOT / "app/config.py",
    ]
    source_hashes = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in source_paths
    }
    settings = __import__("app.config", fromlist=["get_settings"]).get_settings()
    config_fingerprint = sha256_json(
        {
            "base": config_fingerprint,
            "implementation_sources": source_hashes,
            "model_settings": {
                "provider": settings.llm_provider,
                "model": settings.llm_model,
                "sql_analytics_months": settings.sql_analytics_months,
                "graph_max_hops": settings.graph_max_hops,
                "rerank_top_k": settings.rerank_top_k,
                "reranker_backend": settings.reranker_backend,
                "reranker_model": settings.reranker_model,
            },
            "variant_configs": json.loads((HERE / "VARIANT-CONFIGS.json").read_text(encoding="utf-8")),
        }
    )
    limits = account_config["limits"]
    quota = QuotaTracker(limits)
    seed_rows = []
    if SEED_RESULT_PATH or SEED_MANIFEST_PATH:
        if not SEED_RESULT_PATH or not SEED_MANIFEST_PATH:
            raise RuntimeError("Both seed result and seed manifest paths must be configured.")
        seed_payload = SEED_RESULT_PATH.read_bytes()
        source_manifest = json.loads(SEED_MANIFEST_PATH.read_text(encoding="utf-8"))
        source_results_sha256 = hashlib.sha256(seed_payload).hexdigest()
        if source_manifest.get("results_sha256") != source_results_sha256:
            raise RuntimeError("Seed result checksum differs from its historical manifest.")
        historical_rows = [
            json.loads(line)
            for line in seed_payload.decode("utf-8").splitlines()
            if line.strip()
        ]
        seed_row = next(
            (
                row
                for row in historical_rows
                if row.get("question_id") == "SEM-01" and row.get("variant") == "A"
            ),
            None,
        )
        if seed_row is None:
            raise RuntimeError("Historical result does not contain SEM-01/A.")
        seed_rows.append(
            {
                "row": seed_row,
                "source_manifest": source_manifest,
                "source_results_sha256": source_results_sha256,
                "source_row_sha256": sha256_json(seed_row),
            }
        )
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
        current_corpus_fingerprint=_runtime_corpus_fingerprint,
        vector_index_metadata_fingerprint=corpus_checksums["vector_index_metadata_checksum"],
        seed_rows=seed_rows,
        run_id=os.environ.get("PILOT_RUN_ID"),
    )


if __name__ == "__main__":
    main()

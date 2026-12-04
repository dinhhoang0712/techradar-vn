"""Create local SHA-256 fingerprints without saving database rows or dumps.

PostgreSQL exports stream through the process and are hashed in memory only.
Neo4j fingerprints are computed inside a read transaction in the running RAG
container. This records a fingerprint, not a restorable snapshot.
"""

from __future__ import annotations

import hashlib
import csv
import io
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

PG_COMPONENTS = {
    "postgres_articles": """
        SELECT id,source_url,source_platform,title,content,published_at,crawled_at,
               content_hash,is_duplicate,duplicate_of,entity_techs,entity_orgs,
               entity_locs,quality_score,status,processed_at,created_at
        FROM public.dp_processed_articles ORDER BY id
    """,
    "postgres_jobs": """
        SELECT id,source_url,source_platform,job_title,company_name,company_location,
               salary,level,description,requirement,benefit,skills,technologies,
               content_hash,is_duplicate,quality_score,status,processed_at,created_at,
               company_industry,company_size
        FROM public.dp_processed_jobs ORDER BY id
    """,
    "postgres_analytics": """
        SELECT id,technology_name,month,job_count,article_count,growth_rate,
               yoy_growth,mom_growth,ranking
        FROM public.tech_analytics ORDER BY id
    """,
}

NEO4J_SCRIPT = r'''
import asyncio,hashlib,json
from neo4j import AsyncGraphDatabase,READ_ACCESS
from app.config import get_settings

QUERIES = [
 ("neo4j_articles", "MATCH (a:Article) RETURN a.id AS id,a.title AS title,a.content AS content,a.url AS url,a.source_url AS source_url,a.source_platform AS source_platform,a.published_date AS published_date ORDER BY id"),
 ("neo4j_article_embeddings", "MATCH (a:Article) WHERE a.embedding IS NOT NULL RETURN a.id AS id,a.embedding AS embedding ORDER BY id"),
 ("neo4j_jobs", "MATCH (j:Job) RETURN j.id AS id,properties(j) AS properties ORDER BY id"),
 ("neo4j_companies", "MATCH (c:Company) RETURN c.id AS id,properties(c) AS properties ORDER BY id"),
 ("neo4j_relationships", "MATCH (s)-[r]->(t) WHERE (s:Article OR s:Job OR s:Company OR s:Technology OR s:Skill OR s:Location OR s:Cluster) AND (t:Article OR t:Job OR t:Company OR t:Technology OR t:Skill OR t:Location OR t:Cluster) RETURN labels(s) AS source_labels,coalesce(s.id,s.name) AS source_id,type(r) AS relationship,properties(r) AS relationship_properties,labels(t) AS target_labels,coalesce(t.id,t.name) AS target_id ORDER BY relationship,source_id,target_id"),
 ("neo4j_vector_index_metadata", "SHOW INDEXES YIELD name,type,entityType,labelsOrTypes,properties,options,state RETURN name,type,entityType,labelsOrTypes,properties,options,state ORDER BY name"),
]

def encoded(value):
 return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()

async def main():
 s=get_settings(); uri=s.active_neo4j_uri
 if uri.startswith("neo4j+s://"): uri=uri.replace("neo4j+s://","neo4j+ssc://",1)
 driver=AsyncGraphDatabase.driver(uri,auth=(s.active_neo4j_username,s.active_neo4j_password))
 output={}
 async with driver.session(default_access_mode=READ_ACCESS,fetch_size=100) as session:
  tx=await session.begin_transaction()
  try:
   for name,query in QUERIES:
    digest=hashlib.sha256(); count=0
    result=await tx.run(query)
    async for record in result:
     digest.update(encoded(record.data())); digest.update(b"\n"); count+=1
    output[name]={"row_count":count,"sha256":digest.hexdigest()}
   await tx.rollback()
  finally:
   await tx.close()
 await driver.close()
 print(json.dumps(output,sort_keys=True,separators=(",",":")))

asyncio.run(main())
'''


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def fingerprint_postgres() -> dict[str, dict[str, Any]]:
    script = ["BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;"]
    for name, select in PG_COMPONENTS.items():
        script.append(
            "COPY (SELECT '"
            + name
            + "',to_jsonb(x)::text FROM ("
            + select
            + ") AS x) TO STDOUT WITH (FORMAT CSV, DELIMITER E'\\t', QUOTE '\"', ESCAPE '\"');"
        )
    script.append("COMMIT;")
    process = subprocess.Popen(
        [
            "docker", "exec", "-i", "techradar-postgres",
            "psql", "-qAt", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "techradar",
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert process.stdin is not None and process.stdout is not None
    process.stdin.write("\n".join(script).encode("utf-8"))
    process.stdin.close()
    digests = {name: hashlib.sha256() for name in PG_COMPONENTS}
    counts = dict.fromkeys(PG_COMPONENTS, 0)
    stdout = io.TextIOWrapper(process.stdout, encoding="utf-8", newline="")
    for fields in csv.reader(stdout, delimiter="\t", quotechar='"', doublequote=True):
        if not fields:
            continue
        if len(fields) != 2:
            raise RuntimeError("Unexpected PostgreSQL COPY record shape; row values were not logged.")
        name = fields[0]
        digests[name].update(fields[1].encode("utf-8"))
        digests[name].update(b"\n")
        counts[name] += 1
    stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
    code = process.wait()
    if code:
        raise RuntimeError(f"Read-only PostgreSQL fingerprint query failed (exit={code}): {stderr[:300]}")
    return {
        name: {"row_count": counts[name], "sha256": digests[name].hexdigest()}
        for name in PG_COMPONENTS
    }


def fingerprint_neo4j() -> dict[str, dict[str, Any]]:
    process = subprocess.run(
        ["docker", "exec", "-i", "techradar-rag", "python", "-"],
        input=NEO4J_SCRIPT,
        text=True,
        capture_output=True,
        check=False,
    )
    if process.returncode:
        raise RuntimeError(
            f"Read-only Neo4j fingerprint query failed (exit={process.returncode}): "
            f"{process.stderr[-500:]}"
        )
    lines = [line for line in process.stdout.splitlines() if line.startswith("{")]
    if not lines:
        raise RuntimeError("Neo4j fingerprint process returned no JSON checksum manifest.")
    return json.loads(lines[-1])


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    started = datetime.now(timezone.utc)
    components = fingerprint_postgres()
    components.update(fingerprint_neo4j())
    input_files = {
        "benchmark_60": ROOT / "research-export/scientific-experiments/EXP-02/rag_benchmark.jsonl",
        "development_split_12": ROOT / "research-export/scientific-experiments/EXP-02/development_set.jsonl",
        "held_out_split_48": ROOT / "research-export/scientific-experiments/EXP-02/test_set.jsonl",
        "pilot_ground_truth_6": HERE / "PILOT-GROUND-TRUTH-REVISION.jsonl",
        "prompt_builder": ROOT / "services/ai-rag-core/app/core/prompt_builder.py",
        "system_prompt": ROOT / "services/ai-rag-core/app/prompts/system_prompt.txt",
        "rag_template": ROOT / "services/ai-rag-core/app/prompts/rag_template.txt",
        "variant_configuration": HERE / "VARIANT-CONFIGS.json",
        "rate_limit_configuration": HERE / "RATE-LIMIT-CONFIG.json",
        "runner_core": HERE / "runner_core.py",
        "pilot_runner": HERE / "run_rag_pilot_v2.py",
        "fingerprint_tool": HERE / "fingerprint_corpus.py",
        "offline_test_code": HERE / "tests" / "test_runner_core.py",
        "retriever_vector": ROOT / "services/ai-rag-core/app/core/retriever.py",
        "retriever_graph": ROOT / "services/ai-rag-core/app/core/retriever_graph.py",
        "retriever_sql": ROOT / "services/ai-rag-core/app/core/retriever_sql.py",
        "retriever_expansion": ROOT / "services/ai-rag-core/app/core/retriever_graph_expand.py",
        "context_ranker": ROOT / "services/ai-rag-core/app/core/context_ranker.py",
        "reranker": ROOT / "services/ai-rag-core/app/core/reranker.py",
        "strategy_selector": ROOT / "services/ai-rag-core/app/core/strategy_selector.py",
        "model_settings": ROOT / "services/ai-rag-core/app/config.py",
    }
    input_checksums = {
        name: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
        for name, path in input_files.items()
    }
    corpus_components = {
        name: value
        for name, value in components.items()
        if name not in {"neo4j_vector_index_metadata"}
    }
    corpus_fingerprint = _canonical_hash(corpus_components)
    manifest = {
        "schema_version": 1,
        "status": "FINGERPRINTED",
        "snapshot_type": "component_checksums_only_not_restorable",
        "corpus_id": f"rag-corpus-2026-12-04-{corpus_fingerprint[:16]}",
        "started_at": started.isoformat(),
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "collection_consistency": "PostgreSQL tables share one REPEATABLE READ READ ONLY transaction; Neo4j components share one read transaction; no cross-database atomic snapshot guarantee.",
        "write_operations": 0,
        "provider_api_calls": 0,
        "api_cost_usd": 0,
        "components": components,
        "corpus_fingerprint_sha256": corpus_fingerprint,
        "input_checksums": input_checksums,
        "vector_index_metadata_checksum": components["neo4j_vector_index_metadata"]["sha256"],
        "recoverability": "The checksum manifest cannot restore rows or embeddings. Raw export/snapshot was not written.",
        "sensitive_data_policy": "Rows were streamed through memory for hashing only; no row payloads, descriptions, URLs, embedding vectors, or credentials are written to this artifact.",
    }
    checksums_path = HERE / "CORPUS-CHECKSUMS.json"
    checksums_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (HERE / "CORPUS-MANIFEST.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "manifest_status": "FINGERPRINTED_NOT_FROZEN",
                "corpus_id": manifest["corpus_id"],
                "fingerprint_sha256": corpus_fingerprint,
                "checksums_artifact": "CORPUS-CHECKSUMS.json",
                "recoverable_snapshot": False,
                "reason": "Only deterministic checksums/counts were persisted; no raw corpus snapshot is stored.",
                "database_mutations": False,
                "provider_api_calls": 0,
                "api_cost_usd": 0,
                "observed_at": manifest["completed_at"],
                "cross_database_atomicity": False,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": manifest["status"], "corpus_id": manifest["corpus_id"], "components": len(components), "write_operations": 0, "api_calls": 0}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FINGERPRINT_FAILED: {type(exc).__name__}; details suppressed", file=sys.stderr)
        raise SystemExit(1)

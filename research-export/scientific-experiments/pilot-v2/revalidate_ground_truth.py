"""Recheck approved pilot evidence without exporting database row payloads."""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
QUERY_DIR = ROOT / "research-export/scientific-experiments/checkpoint-3/evidence-queries"
GROUND_TRUTH = HERE / "PILOT-GROUND-TRUTH-REVISION.jsonl"
OUTPUT = ROOT / "research-export/scientific-experiments/live-pilot/GROUND-TRUTH-REVALIDATION.json"

sys.path.insert(0, str(ROOT / "services/ai-rag-core"))
sys.path.insert(0, str(HERE))

from sqlalchemy import text  # noqa: E402
from app.db.neo4j_client import get_driver  # noqa: E402
from app.db.postgres_client import get_session_factory  # noqa: E402
from neo4j import READ_ACCESS  # noqa: E402
from run_rag_pilot_v2 import _runtime_corpus_fingerprint  # noqa: E402

QUESTION_IDS = ("SEM-01", "TEC-01", "COM-01", "MUL-01", "SQL-01", "UNA-01")
ARTICLE_IDS = (
    "4946c0ba092e503d4e3de89dad6fb795",
    "dff036760baf3610ef32d6c5b723c5b2",
    "e8b4feeb80b4d584e1226f84b5114a48",
)
JOB_IDS = (
    "177c7d82d746926a226d725e78efef5a",
    "0e3493c63d11281635182ab800ee9e4b",
    "ecfba890e3b4e06533b6f6fc32051b78",
    "e5a98d148b906db41787036c73ecc043",
)
FUTURE_INTENT = re.compile(r"(future|forecast|planned.?hir|hir(e|ing).?plan|headcount)")


def select_statements(path: Path) -> list[str]:
    return [
        statement.strip()
        for statement in path.read_text(encoding="utf-8").split(";")
        if statement.strip().upper().startswith("SELECT ")
    ]


def sha256_text(value: str | None) -> str | None:
    if value is None:
        return None
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalized_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", str(value or "").casefold()).strip()


async def main() -> int:
    candidates = {
        row["question_id"]: row
        for row in (
            json.loads(line)
            for line in GROUND_TRUTH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    if set(candidates) != set(QUESTION_IDS):
        raise RuntimeError("Pilot ground-truth set differs from the six approved question IDs.")

    before = await _runtime_corpus_fingerprint()
    sql_rows: dict[str, list[list[dict[str, Any]]]] = {}
    async with get_session_factory()() as session:
        async with session.begin():
            await session.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
            for question_id in QUESTION_IDS:
                statements = select_statements(QUERY_DIR / f"{question_id}.sql")
                question_results = []
                for statement in statements:
                    result = await session.execute(text(statement))
                    question_results.append([dict(row) for row in result.mappings().all()])
                sql_rows[question_id] = question_results

    driver = await get_driver()
    graph_rows: dict[str, list[dict[str, Any]]] = {}
    async with driver.session(default_access_mode=READ_ACCESS, fetch_size=100) as session:
        tx = await session.begin_transaction()
        try:
            for question_id in QUESTION_IDS:
                query_path = QUERY_DIR / f"{question_id}.cypher"
                if not query_path.exists():
                    graph_rows[question_id] = []
                    continue
                query = query_path.read_text(encoding="utf-8")
                result = await tx.run(query)
                graph_rows[question_id] = [record.data() async for record in result]
            await tx.rollback()
        finally:
            await tx.close()
    after = await _runtime_corpus_fingerprint()
    stable = before == after

    sem_sql = {row["id"]: row for row in sql_rows["SEM-01"][0]}
    sem_graph = {row["article_id"]: row for row in graph_rows["SEM-01"]}
    sem_terms = {
        ARTICLE_IDS[0]: ("docker", "kubernetes", "devops", "python"),
        ARTICLE_IDS[1]: ("python", "pytorch", "tensorflow", "hugging face", "fastapi", "django"),
    }
    sem_matches = []
    for article_id, terms in sem_terms.items():
        sql_row = sem_sql.get(article_id, {})
        graph_row = sem_graph.get(article_id, {})
        content = normalized_text(sql_row.get("content"))
        sem_matches.append(
            {
                "article_id": article_id,
                "source_platform": sql_row.get("source_platform"),
                "sql_graph_content_match": content == normalized_text(graph_row.get("content")),
                "content_sha256": sha256_text(content),
                "content_hash_present": bool(sql_row.get("content_hash")),
                "body_term_support": {term: term in content for term in terms},
            }
        )
    demo = sem_sql.get(ARTICLE_IDS[2], {})
    sem_support = {
        "container_orchestration": (
            sem_matches[0]["body_term_support"]["python"]
            and sem_matches[0]["body_term_support"]["docker"]
            and sem_matches[0]["body_term_support"]["kubernetes"]
        ),
        "ai_data_science": (
            sem_matches[1]["body_term_support"]["python"]
            and (
                sem_matches[1]["body_term_support"]["pytorch"]
                or sem_matches[1]["body_term_support"]["tensorflow"]
            )
        ),
        "backend_web": (
            sem_matches[1]["body_term_support"]["python"]
            and (
                sem_matches[1]["body_term_support"]["fastapi"]
                or sem_matches[1]["body_term_support"]["django"]
            )
        ),
    }

    tec_sql = {row["id"]: row for row in sql_rows["TEC-01"][0]}
    tec_job = tec_sql.get(JOB_IDS[0], {})
    tec_graph = graph_rows["TEC-01"]
    tec_req_edges = {
        item.get("technology")
        for row in tec_graph
        for item in row.get("requirements", [])
        if item.get("relationship") == "REQUIRES"
    }
    tec_company_edges = {
        row.get("company_id")
        for row in tec_graph
        if row.get("company_relationship") == "POSTED_BY"
    }

    com_sql = {row["job_id"]: row for row in sql_rows["COM-01"][0]}
    com_graph = {row["job_id"]: row for row in graph_rows["COM-01"]}
    com_matches = []
    for job_id in JOB_IDS[1:]:
        sql_row = com_sql.get(job_id, {})
        graph_row = com_graph.get(job_id, {})
        location = str(sql_row.get("company_location") or "")
        com_matches.append(
            {
                "job_id": job_id,
                "company_id": graph_row.get("company_id"),
                "company_name": graph_row.get("company_name"),
                "job_location_contains_hanoi": "hà nội" in location.casefold(),
                "posted_by_relationship": graph_row.get("posted_relationship"),
                "location_text_sha256": sha256_text(location),
            }
        )

    mul_sql = {row["job_id"]: row for row in sql_rows["MUL-01"][0]}
    mul_job = mul_sql.get(JOB_IDS[1], {})
    mul_edges = {
        str(row.get("other_technology") or "").casefold()
        for row in graph_rows["MUL-01"]
    }
    mul_edges.update(
        str(row.get("python") or "").casefold()
        for row in graph_rows["MUL-01"]
    )

    analytics_rows = {
        row["month"].isoformat(): {
            "analytics_row_id": row["analytics_row_id"],
            "technology_name": row["technology_name"],
            "job_count": row["job_count"],
            "article_count": row["article_count"],
        }
        for row in sql_rows["SQL-01"][0]
    }
    schema_rows = sql_rows["UNA-01"][0]
    coverage_rows = sql_rows["UNA-01"][1]
    columns = [row["column_name"] for row in schema_rows]
    coverage = coverage_rows[0] if coverage_rows else {}
    graph_properties = graph_rows["UNA-01"]
    all_property_keys = [
        str(row.get("property_key") or "")
        for row in graph_properties
    ]

    records = {
        "SEM-01": {
            "answer_unchanged": all(
                row["sql_graph_content_match"]
                and row["content_hash_present"]
                for row in sem_matches
            )
            and sum(sem_support.values()) >= 2
            and bool(demo)
            and not demo.get("content_hash"),
            "articles": sem_matches,
            "supported_themes": sem_support,
            "excluded_demo_article": {
                "article_id": ARTICLE_IDS[2],
                "present": bool(demo),
                "content_hash_present": bool(demo.get("content_hash")),
            },
        },
        "TEC-01": {
            "answer_unchanged": (
                bool(tec_job)
                and "python" in str(tec_job.get("requirement") or "").casefold()
                and any("python" in str(edge).casefold() for edge in tec_req_edges)
                and "vng-corporation" in tec_company_edges
            ),
            "job_id": JOB_IDS[0],
            "status": tec_job.get("status"),
            "company_name": tec_job.get("company_name"),
            "requirement_sha256": sha256_text(str(tec_job.get("requirement") or "")),
            "python_requirement_text": "python" in str(tec_job.get("requirement") or "").casefold(),
            "graph_requires_python": any("python" in str(edge).casefold() for edge in tec_req_edges),
            "graph_posted_by_company_ids": sorted(tec_company_edges),
        },
        "COM-01": {
            "answer_unchanged": len(com_matches) == 3
            and all(
                row["job_location_contains_hanoi"]
                and row["posted_by_relationship"] == "POSTED_BY"
                and row["company_id"]
                for row in com_matches
            ),
            "validated_pairs": com_matches,
        },
        "MUL-01": {
            "answer_unchanged": (
                bool(mul_job)
                and "python" in normalized_text(mul_job.get("requirement"))
                and {"python", "java", "javascript"}.issubset(mul_edges)
                and any(row.get("company_relationship") == "POSTED_BY" for row in graph_rows["MUL-01"])
            ),
            "job_id": JOB_IDS[1],
            "company_name": mul_job.get("company_name"),
            "requirements_sha256": sha256_text(str(mul_job.get("requirement") or "")),
            "technology_edges": sorted(mul_edges),
        },
        "SQL-01": {
            "answer_unchanged": analytics_rows == {
                "2026-07-01": {
                    "analytics_row_id": 1637,
                    "technology_name": "Python",
                    "job_count": 145,
                    "article_count": 44,
                },
                "2026-12-01": {
                    "analytics_row_id": 13297,
                    "technology_name": "Python",
                    "job_count": 145,
                    "article_count": 0,
                },
            },
            "values": analytics_rows,
        },
        "UNA-01": {
            "answer_unchanged": (
                str(coverage.get("earliest_analytics_month")) == "2013-04-01"
                and str(coverage.get("latest_analytics_month")) == "2026-12-01"
                and coverage.get("observed_months") == 106
                and not any(FUTURE_INTENT.search(column) for column in columns)
                and not any(FUTURE_INTENT.search(key) for key in all_property_keys)
            ),
            "earliest_analytics_month": str(coverage.get("earliest_analytics_month")),
            "latest_analytics_month": str(coverage.get("latest_analytics_month")),
            "observed_month_count": coverage.get("observed_months"),
            "future_intent_column_names_found": sorted(
                column for column in columns if FUTURE_INTENT.search(column)
            ),
            "future_intent_graph_property_keys_found": sorted(
                key for key in all_property_keys if FUTURE_INTENT.search(key)
            ),
        },
    }
    approved = all(row.get("human_review_decision") == "APPROVED" for row in candidates.values())
    all_unchanged = all(item["answer_unchanged"] for item in records.values())
    result = {
        "schema_version": 1,
        "status": (
            "REVALIDATED_MATCHES_REVISION_2"
            if stable and approved and all_unchanged
            else "REVIEW_REQUIRED"
        ),
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "corpus_fingerprint_before": before["corpus_fingerprint"],
        "corpus_fingerprint_after": after["corpus_fingerprint"],
        "corpus_stable_during_evidence_queries": stable,
        "prior_approval": {
            "reviewed_commit": "6907fb8a5d57e44412474eba17756b8aec0797b6",
            "revision": 2,
            "review_date": "2026-12-04",
            "human_reviewer": "Project owner",
            "human_approval_preserved": approved,
            "approval_artifact": "live-pilot/HUMAN-REVIEW-RECORD.md",
        },
        "questions": records,
        "changed_question_ids": [
            question_id
            for question_id, item in records.items()
            if not item["answer_unchanged"]
        ],
        "raw_article_content_or_job_descriptions_saved": False,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if result["status"] == "REVALIDATED_MATCHES_REVISION_2":
        corpus_id = f"rag-corpus-2026-12-04-{before['corpus_fingerprint'][:16]}"
        revalidated = []
        for question_id in QUESTION_IDS:
            row = dict(candidates[question_id])
            row["corpus_snapshot"] = corpus_id
            row["corpus_fingerprint"] = before["corpus_fingerprint"]
            revalidated.append(row)
        (OUTPUT.parent / "PILOT-GROUND-TRUTH-REVISION-2.jsonl").write_text(
            "".join(
                json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
                for row in revalidated
            ),
            encoding="utf-8",
        )
    print(json.dumps({
        "status": result["status"],
        "corpus_fingerprint": result["corpus_fingerprint_before"],
        "stable": stable,
        "unchanged_questions": sum(item["answer_unchanged"] for item in records.values()),
        "changed_question_ids": result["changed_question_ids"],
    }, ensure_ascii=False))
    return 0 if result["status"] == "REVALIDATED_MATCHES_REVISION_2" else 2


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

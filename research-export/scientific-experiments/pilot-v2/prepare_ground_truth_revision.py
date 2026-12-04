"""Build a rubric-only pilot ground-truth revision; never approves human review."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "checkpoint-3" / "PILOT-GROUND-TRUTH.jsonl"
OUTPUT = HERE / "PILOT-GROUND-TRUTH-REVISION.jsonl"
MANIFEST = HERE / "GROUND-TRUTH-REVISION-MANIFEST.json"

RUBRICS = {
    "SEM-01": (
        "Accept at least two evidence-supported themes that connect Python to article-body content. "
        "Do not require a complete topic list or claim full-corpus coverage; title/tag-only support is insufficient."
    ),
    "TEC-01": (
        "Accept any job in the fingerprinted corpus with direct, valid Python requirement evidence, including "
        "source requirement text or a same-job REQUIRES edge. Require the returned job to match its cited evidence; "
        "the selected VNG posting is one example, not the only accepted answer."
    ),
    "COM-01": (
        "For each returned company, verify at least one matching job ID, a PostgreSQL posting location containing "
        "Hà Nội, and a same-job POSTED_BY company ID. Report both the number of companies returned and the number "
        "verified. Score as verified returned companies / returned companies (report N/A when none are returned); "
        "do not penalize valid companies outside the non-exhaustive seed pool and do not claim recall."
    ),
    "MUL-01": (
        "Accept any evidence-backed Job–Technology–Company path where the same job has a Python requirement and "
        "a company posting edge. Distinguish technologies mentioned or extracted from technologies explicitly "
        "required together. Preserve alternatives such as 'Java or JavaScript or Python'; do not imply joint "
        "mandatory requirements unless source wording supports that interpretation."
    ),
    "SQL-01": (
        "Require the exact month-to-pair mapping: July 2026 job_count=145/article_count=44 and December 2026 "
        "job_count=145/article_count=0, and verify both against the runtime corpus fingerprint and saved SQL "
        "evidence. Treat them as stored analytics values, not verified market totals."
    ),
    "UNA-01": (
        "Accept a semantically equivalent refusal that says the corpus cannot establish with certainty which "
        "company will hire the most AI engineers next quarter. The answer must distinguish historical aggregates "
        "or projections from direct employer intent and must not provide an unsupported ranking."
    ),
}


def main() -> None:
    source_bytes = SOURCE.read_bytes()
    rows = [json.loads(line) for line in source_bytes.decode("utf-8").splitlines() if line.strip()]
    if {row["question_id"] for row in rows} != set(RUBRICS):
        raise ValueError("Ground-truth source does not contain the expected six pilot questions.")
    for row in rows:
        row["review_rubric"] = RUBRICS[row["question_id"]]
        row["revision"] = 2
        row["review_status"] = "MACHINE_VERIFIED_PENDING_HUMAN_REVIEW"
        row["ground_truth_source"] = "MACHINE_VERIFIED_PENDING_HUMAN_REVIEW"
        if row["question_id"] == "SQL-01":
            row["evidence_timestamp"] = "2026-12-04T00:00:21.352172Z"
    output_bytes = b"".join(
        json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
        for row in rows
    )
    OUTPUT.write_bytes(output_bytes)
    manifest = {
        "schema_version": 1,
        "revision": 2,
        "question_ids": [row["question_id"] for row in rows],
        "questions_changed": False,
        "rubrics_changed": True,
        "source_path": str(SOURCE.relative_to(HERE.parent.parent)),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "revision_path": OUTPUT.name,
        "revision_sha256": hashlib.sha256(output_bytes).hexdigest(),
        "human_reviewed": 0,
        "status": "MACHINE_VERIFIED_PENDING_HUMAN_REVIEW",
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

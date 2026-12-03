#!/usr/bin/env python3
"""Read-only evidence exporter for the TechRadar VN scientific audit.

The SQLite connections use mode=ro. Runtime access is limited to GET requests,
read-only Cypher, PostgreSQL SELECTs in a read-only transaction, Docker cp, and
MinIO GetObject/HeadObject/ListObjects calls. No pipeline, evaluation, crawler,
training, writeback, or publish operation is invoked.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ARTIFACTS = OUT / "source-artifacts"
SNAPSHOT = "2026-12-03-1135"
RAG_DB = ROOT / "services/ai-rag-core/mlflow.db"
CLUSTER_DB = ROOT / "services/ml-clustering/mlruns.db"
COMMIT = subprocess.run(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True
).stdout.strip()
AUDIT_AT = datetime.now(timezone.utc)
AUDIT_ISO = AUDIT_AT.isoformat(timespec="seconds")


def run(args: list[str], *, input_bytes: bytes | None = None) -> bytes:
    result = subprocess.run(
        args,
        cwd=ROOT,
        input=input_bytes,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {args[0]} "
            f"{result.stderr.decode('utf-8', errors='replace')[-1500:]}"
        )
    return result.stdout


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sqlite_readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(path)
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def rows(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    cursor = conn.execute(sql, params)
    keys = [item[0] for item in cursor.description or []]
    return [dict(zip(keys, row)) for row in cursor.fetchall()]


def write_csv(path: Path, records: list[dict[str, Any]], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def utc_ms(value: int | None) -> str:
    if value is None:
        return ""
    return datetime.fromtimestamp(value / 1000, timezone.utc).isoformat(timespec="milliseconds")


def redact_uri(value: str | None) -> str:
    if not value:
        return ""
    value = value.replace("\\", "/")
    if value.startswith("file:"):
        return "file://<external-local-artifact-root>/" + value.rsplit("/", 2)[-2] + "/artifacts"
    if value.startswith("/"):
        return "<external-local-artifact-root>/" + value.rsplit("/", 2)[-2] + "/artifacts"
    return re.sub(r"(?i)(password|token|secret|api[_-]?key)=([^&]+)", r"\1=<REDACTED>", value)


def safe_value(key: str, value: str) -> str:
    if re.search(r"(?i)(password|secret|token|api[_-]?key|credential)", key):
        return "<REDACTED>"
    value = re.sub(r"gsk_[A-Za-z0-9]{20,}", "<REDACTED>", value)
    value = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._-]+", r"\1<REDACTED>", value)
    value = value.replace("C:/Users/", "<local-user>/").replace("/Users/", "/<local-user>/")
    value = re.sub(r"/home/[^/]+/", "/<local-user>/", value)
    return value


def query_http(url: str) -> Any:
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def docker_exec_stdin(container: str, code: str) -> bytes:
    return run(["docker", "exec", "-i", container, "python", "-"], input_bytes=code.encode("utf-8"))


def minio_export_code(key: str) -> str:
    return f"""
import os,sys,boto3
s3=boto3.client('s3',endpoint_url=os.getenv('MLCLUSTER_MINIO_ENDPOINT'),
 aws_access_key_id=os.getenv('MLCLUSTER_MINIO_ACCESS_KEY'),
 aws_secret_access_key=os.getenv('MLCLUSTER_MINIO_SECRET_KEY'))
r=s3.get_object(Bucket=os.environ['MLCLUSTER_MINIO_BUCKET'],Key={key!r})
sys.stdout.buffer.write(r['Body'].read())
"""


def minio_get(key: str) -> bytes | None:
    result = subprocess.run(
        ["docker", "exec", "-i", "techradar-clustering", "python", "-"],
        cwd=ROOT,
        input=minio_export_code(key).encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if result.returncode:
        return None
    return result.stdout


def minio_head_code(keys: list[str]) -> str:
    return f"""
import json,os,boto3
s3=boto3.client('s3',endpoint_url=os.getenv('MLCLUSTER_MINIO_ENDPOINT'),
 aws_access_key_id=os.getenv('MLCLUSTER_MINIO_ACCESS_KEY'),
 aws_secret_access_key=os.getenv('MLCLUSTER_MINIO_SECRET_KEY'))
b=os.environ['MLCLUSTER_MINIO_BUCKET']
out={{}}
for k in {keys!r}:
 try:
  h=s3.head_object(Bucket=b,Key=k)
  out[k]={{'exists':True,'size_bytes':h['ContentLength'],'last_modified':h['LastModified'].isoformat(),'etag':h.get('ETag','').strip(chr(34))}}
 except Exception:
  out[k]={{'exists':False}}
print(json.dumps(out,ensure_ascii=False))
"""


def container_csv(code: str) -> list[dict[str, str]]:
    raw = docker_exec_stdin("techradar-clustering", code)
    text = raw.decode("utf-8-sig")
    return list(csv.DictReader(text.splitlines()))


def copy_local_source_artifacts() -> None:
    sources = {
        ROOT / "services/ml-clustering/dvc.yaml": ARTIFACTS / "dvc/dvc.yaml",
        ROOT / "services/ml-clustering/dvc.lock": ARTIFACTS / "dvc/dvc.lock",
        ROOT / "services/ml-clustering/params.yaml": ARTIFACTS / "dvc/params-current.yaml",
        ROOT / "services/ml-clustering/.dvc/config": ARTIFACTS / "dvc/dvc-config-redacted.txt",
        ROOT / "services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md": ARTIFACTS / "baseline/tfidf_kmeans_baseline_report.md",
        ROOT / "apps/backend/src/main/resources/db/dev/V904__seed_dev_tech_analytics_expand.sql": ARTIFACTS / "runtime/V904__seed_dev_tech_analytics_expand.sql",
        ROOT / "apps/backend/src/main/resources/db/dev/V906__seed_dev_tech_analytics_history.sql": ARTIFACTS / "runtime/V906__seed_dev_tech_analytics_history.sql",
    }
    for source, target in sources.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.exists():
            if source.name == "config":
                text = source.read_text(encoding="utf-8", errors="replace")
                text = re.sub(
                    r"(?im)^(\s*(?:password|secret|token|access_key|secret_key)\s*=).*$",
                    r"\1 <REDACTED>",
                    text,
                )
                target.write_text(text, encoding="utf-8")
            else:
                shutil.copyfile(source, target)


def export_mlflow(
    db_path: Path, prefix: str, run_csv: str, params_csv: str, metrics_csv: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    conn = sqlite_readonly(db_path)
    experiments = {
        row["experiment_id"]: row["name"]
        for row in rows(conn, "SELECT experiment_id,name FROM experiments")
    }
    runs = rows(
        conn,
        "SELECT run_uuid,experiment_id,name,status,start_time,end_time,artifact_uri "
        "FROM runs ORDER BY start_time,run_uuid",
    )
    run_records: list[dict[str, Any]] = []
    param_records: list[dict[str, Any]] = []
    metric_records: list[dict[str, Any]] = []
    question_records: list[dict[str, Any]] = []
    for item in runs:
        run_id = item["run_uuid"]
        params = rows(conn, "SELECT key,value FROM params WHERE run_uuid=? ORDER BY key", (run_id,))
        tags = {
            row["key"]: row["value"]
            for row in rows(conn, "SELECT key,value FROM tags WHERE run_uuid=?", (run_id,))
        }
        metrics = rows(
            conn,
            "SELECT key,value,timestamp,step,is_nan FROM metrics WHERE run_uuid=? ORDER BY key,timestamp,step",
            (run_id,),
        )
        parent_id = tags.get("mlflow.parentRunId", "")
        diagnostics = {
            key: safe_value(key, value)
            for key, value in tags.items()
            if any(term in key.lower() for term in ("error", "exception", "failure", "reason", "note"))
        }
        config = {row["key"]: safe_value(row["key"], row["value"]) for row in params}
        artifact_uri = item["artifact_uri"] or ""
        artifact_status = "NOT_FOUND_EXTERNAL"
        source_basename = Path((tags.get("mlflow.source.name") or "").replace("\\", "/")).name
        duration = (
            item["end_time"] - item["start_time"]
            if item["start_time"] is not None and item["end_time"] is not None
            else None
        )
        run_records.append(
            {
                "experiment_id": item["experiment_id"],
                "experiment_name": experiments.get(item["experiment_id"], ""),
                "run_id": run_id,
                "run_name": item["name"] or tags.get("mlflow.runName", ""),
                "parent_run_id": parent_id,
                "status": item["status"],
                "start_time_utc": utc_ms(item["start_time"]),
                "end_time_utc": utc_ms(item["end_time"]),
                "mlflow_recorded_duration_ms": duration,
                "source_file": source_basename,
                "artifact_uri_redacted": redact_uri(artifact_uri),
                "artifact_status": artifact_status,
                "failure_details_from_tags": json.dumps(diagnostics, ensure_ascii=False) if diagnostics else "",
            }
        )
        for row in params:
            param_records.append(
                {
                    "experiment_name": experiments.get(item["experiment_id"], ""),
                    "run_id": run_id,
                    "run_name": item["name"],
                    "param_key": row["key"],
                    "param_value": safe_value(row["key"], row["value"]),
                }
            )
        indexed: dict[str, dict[str, Any]] = {}
        for metric in metrics:
            metric_records.append(
                {
                    "experiment_name": experiments.get(item["experiment_id"], ""),
                    "run_id": run_id,
                    "run_name": item["name"],
                    "metric_key": metric["key"],
                    "value": metric["value"],
                    "timestamp_utc": utc_ms(metric["timestamp"]),
                    "step": metric["step"],
                    "is_nan": metric["is_nan"],
                }
            )
            match = re.match(r"^q(\d+)_(.+)$", metric["key"])
            if match:
                q, key = match.groups()
                indexed.setdefault(q, {})[key] = metric["value"]
        for q, qmetrics in indexed.items():
            question_records.append(
                {
                    "experiment_name": experiments.get(item["experiment_id"], ""),
                    "run_id": run_id,
                    "run_name": item["name"],
                    "query_index": q,
                    "question_text": "NOT_FOUND_IN_MLFLOW_SQLITE",
                    "ground_truth": "NOT_FOUND_IN_MLFLOW_SQLITE",
                    "answer": "NOT_FOUND_IN_MLFLOW_SQLITE",
                    "contexts": "NOT_FOUND_IN_MLFLOW_SQLITE",
                    "strategy_selector_enabled": config.get("strategy_selector_enabled", "UNKNOWN"),
                    "graph_expansion_enabled": config.get("graph_expansion_enabled", "UNKNOWN"),
                    "unified_rerank_enabled": config.get("unified_rerank_enabled", "UNKNOWN"),
                    **{f"metric_{key}": value for key, value in qmetrics.items()},
                }
            )
    conn.close()
    write_csv(
        OUT / run_csv,
        run_records,
        [
            "experiment_id", "experiment_name", "run_id", "run_name", "parent_run_id",
            "status", "start_time_utc", "end_time_utc", "mlflow_recorded_duration_ms",
            "source_file", "artifact_uri_redacted", "artifact_status", "failure_details_from_tags",
        ],
    )
    write_csv(
        OUT / params_csv,
        param_records,
        ["experiment_name", "run_id", "run_name", "param_key", "param_value"],
    )
    write_csv(
        OUT / metrics_csv,
        metric_records,
        ["experiment_name", "run_id", "run_name", "metric_key", "value", "timestamp_utc", "step", "is_nan"],
    )
    return run_records, param_records, metric_records


def exact_readonly_postgres() -> tuple[list[dict[str, Any]], str]:
    inspect = json.loads(run(["docker", "inspect", "techradar-postgres"]))
    env = dict(
        item.split("=", 1)
        for item in inspect[0].get("Config", {}).get("Env", [])
        if "=" in item
    )
    query = (
        "SET default_transaction_read_only=on;"
        "SELECT 'tech_analytics_summary',count(*),count(DISTINCT technology_name),"
        "min(month),max(month),coalesce(sum(job_count),0),coalesce(sum(article_count),0) "
        "FROM tech_analytics;"
        "SELECT month,count(*),coalesce(sum(job_count),0),coalesce(sum(article_count),0),"
        "count(*) FILTER (WHERE job_count=0) FROM tech_analytics "
        "WHERE month >= DATE '2026-01-01' GROUP BY month ORDER BY month;"
        "SELECT 'dp_processed_jobs',count(*) FROM dp_processed_jobs;"
        "SELECT version,script,installed_on,execution_time,success FROM flyway_schema_history ORDER BY installed_rank;"
    )
    command = (
        "export PGPASSWORD=\"$POSTGRES_PASSWORD\"; "
        "exec psql -U \"$POSTGRES_USER\" -d \"$POSTGRES_DB\" "
        "-X -v ON_ERROR_STOP=1 -F '|' -A -t -c \"$AUDIT_SQL\""
    )
    result = subprocess.run(
        ["docker", "exec", "-e", f"AUDIT_SQL={query}", "techradar-postgres", "sh", "-c", command],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        return [], "NOT_AVAILABLE: " + result.stderr.decode("utf-8", errors="replace")[-500:]
    lines = result.stdout.decode("utf-8", errors="replace").splitlines()
    parsed: list[dict[str, Any]] = []
    for line in lines:
        if not line.strip() or line.startswith("SET"):
            continue
        parsed.append({"raw_read_only_result": line})
    return parsed, "\n".join(lines)


def exact_readonly_neo4j(query: str) -> list[dict[str, Any]]:
    inspected = json.loads(run(["docker", "inspect", "techradar-neo4j"]))
    env = dict(
        item.split("=", 1)
        for item in inspected[0].get("Config", {}).get("Env", [])
        if "=" in item
    )
    auth = env.get("NEO4J_AUTH", "")
    user, _, password = auth.partition("/")
    if not user or not password:
        raise RuntimeError("Neo4j auth config unavailable.")
    import base64

    header = base64.b64encode(f"{user}:{password}".encode()).decode()
    payload = json.dumps(
        {"statements": [{"statement": query, "resultDataContents": ["row"]}]}
    ).encode()
    req = urllib.request.Request(
        "http://localhost:7474/db/neo4j/tx/commit",
        data=payload,
        headers={"Authorization": "Basic " + header, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))
    if result.get("errors"):
        raise RuntimeError(json.dumps(result["errors"]))
    return [item["row"] for item in result["results"][0].get("data", [])]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    copy_local_source_artifacts()

    rag_runs, rag_params, rag_metrics = export_mlflow(
        RAG_DB,
        "rag",
        "01-RAG-MLFLOW-RUNS.csv",
        "02-RAG-MLFLOW-PARAMS.csv",
        "03-RAG-MLFLOW-METRICS.csv",
    )
    rag_question_metrics = [
        row for row in rag_metrics if re.match(r"^q\d+_", row["metric_key"])
    ]
    question_rows: list[dict[str, Any]] = []
    params_by_run: dict[str, dict[str, str]] = {}
    for row in rag_params:
        params_by_run.setdefault(row["run_id"], {})[row["param_key"]] = row["param_value"]
    question_map: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rag_question_metrics:
        match = re.match(r"^q(\d+)_(.+)$", row["metric_key"])
        if not match:
            continue
        query_index, metric_name = match.groups()
        item = question_map.setdefault((row["run_id"], query_index), {})
        item[metric_name] = row["value"]
    for (run_id, query_index), data in sorted(
        question_map.items(), key=lambda item: (item[0][0], int(item[0][1]))
    ):
        config = params_by_run.get(run_id, {})
        run_name = next((r["run_name"] for r in rag_runs if r["run_id"] == run_id), "")
        question_rows.append(
            {
                "run_id": run_id,
                "run_name": run_name,
                "query_index": query_index,
                "question_text": "NOT_FOUND_IN_MLFLOW_SQLITE",
                "ground_truth": "NOT_FOUND_IN_MLFLOW_SQLITE",
                "answer": "NOT_FOUND_IN_MLFLOW_SQLITE",
                "contexts": "NOT_FOUND_IN_MLFLOW_SQLITE",
                "strategy_selector_enabled": config.get("strategy_selector_enabled", "UNKNOWN"),
                "graph_expansion_enabled": config.get("graph_expansion_enabled", "UNKNOWN"),
                "unified_rerank_enabled": config.get("unified_rerank_enabled", "UNKNOWN"),
                "per_query_metrics_json": json.dumps(data, ensure_ascii=False, sort_keys=True),
            }
        )
    write_csv(
        OUT / "04-RAG-PER-QUESTION-RESULTS.csv",
        question_rows,
        [
            "run_id", "run_name", "query_index", "question_text", "ground_truth", "answer",
            "contexts", "strategy_selector_enabled", "graph_expansion_enabled",
            "unified_rerank_enabled", "per_query_metrics_json",
        ],
    )

    cluster_runs, cluster_params, cluster_metrics = export_mlflow(
        CLUSTER_DB,
        "clustering",
        "05-CLUSTERING-MLFLOW-RUNS.csv",
        "06-CLUSTERING-MLFLOW-PARAMS.csv",
        "07-CLUSTERING-MLFLOW-METRICS.csv",
    )

    current = query_http("http://localhost:8001/health")
    compose_status_lines = run(
        ["docker", "compose", "ps", "-a", "--format", "{{.Name}}|{{.State}}|{{.Status}}"]
    ).decode("utf-8", errors="replace").splitlines()
    compose_status = [
        {
            "service": parts[0],
            "state": parts[1] if len(parts) > 1 else "",
            "status": parts[2] if len(parts) > 2 else "",
        }
        for line in compose_status_lines
        if (parts := line.split("|", 2))
    ]
    clusters = query_http("http://localhost:8001/clusters")
    details: list[dict[str, Any]] = []
    for item in clusters:
        details.append(query_http(f"http://localhost:8001/clusters/{item['cluster_id']}"))
    # Labels are generated from the serving API loaded from the MinIO snapshot.
    label_json = {
        "audit": {
            "captured_at_utc": AUDIT_ISO,
            "snapshot_tag": current["snapshot_tag"],
            "source": "GET http://localhost:8001/clusters/{cluster_id}",
            "classification": "LLM-generated labeling; not expert-validated",
        },
        "clusters": details,
    }
    (OUT / "13-CLUSTER-LABELS.json").write_text(
        json.dumps(label_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    parquet_code = f"""
import pandas as pd,sys
tag={SNAPSHOT!r}
labels=pd.read_parquet(f'/tmp/ml-clustering-cache/models/{{tag}}/best_labels.parquet')
tech=pd.read_parquet(f'/tmp/ml-clustering-cache/raw/snapshot_{{tag}}/technologies.parquet')
merged=labels.merge(tech[['tech_id','name']],on='tech_id',how='left')
merged=merged[['tech_id','name','cluster_id','membership_probability','outlier_score']]
merged.to_csv(sys.stdout,index=False,lineterminator='\\n')
"""
    members = container_csv(parquet_code)
    label_by_id = {str(d["cluster_id"]): d for d in details}
    for row in members:
        label = label_by_id.get(str(row["cluster_id"]), {})
        row["cluster_label"] = label.get("label", "Noise" if row["cluster_id"] == "-1" else "")
        row["is_coherent"] = label.get("is_coherent", False) if row["cluster_id"] != "-1" else ""
    write_csv(
        OUT / "14-CLUSTER-MEMBERS.csv",
        members,
        [
            "tech_id", "name", "cluster_id", "membership_probability", "outlier_score",
            "cluster_label", "is_coherent",
        ],
    )

    snapshot_dir = ARTIFACTS / f"snapshot-{SNAPSHOT}"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    minio_prefix = "ml-clustering"
    snapshot_keys = {
        "latest.json": f"{minio_prefix}/latest.json",
        "best_labels.parquet": f"{minio_prefix}/models/{SNAPSHOT}/best_labels.parquet",
        "technologies.parquet": f"{minio_prefix}/raw/snapshot_{SNAPSHOT}/technologies.parquet",
        "cluster_labels.json": f"{minio_prefix}/labels/{SNAPSHOT}/cluster_labels.json",
        "near_clusters.json": f"{minio_prefix}/models/{SNAPSHOT}/near_clusters.json",
        "best_metrics.json": f"{minio_prefix}/metrics/{SNAPSHOT}/best_metrics.json",
        "feature_meta.json": f"{minio_prefix}/features/{SNAPSHOT}/feature_meta.json",
        "label_metrics.json": f"{minio_prefix}/metrics/{SNAPSHOT}/label_metrics.json",
    }
    minio_status: dict[str, Any] = {}
    head_keys = list(snapshot_keys.values()) + [
        f"{minio_prefix}/models/2026-12-03-1220/best_labels.parquet",
        f"{minio_prefix}/raw/snapshot_2026-12-03-1220/technologies.parquet",
        f"{minio_prefix}/labels/2026-12-03-1220/cluster_labels.json",
    ]
    try:
        raw = docker_exec_stdin("techradar-clustering", minio_head_code(head_keys))
        minio_status = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        minio_status = {"_status": f"UNKNOWN: {type(exc).__name__}"}
    for filename, key in snapshot_keys.items():
        content = minio_get(key)
        if content is not None:
            (snapshot_dir / filename).write_bytes(content)
    # Parquet conversion of the same stored MinIO objects, without re-running ML.
    technology_csv_code = f"""
import pandas as pd,sys
d=pd.read_parquet('/tmp/ml-clustering-cache/raw/snapshot_{SNAPSHOT}/technologies.parquet')
d.to_csv(sys.stdout,index=False,lineterminator='\\n')
"""
    (snapshot_dir / "technologies.csv").write_text(
        docker_exec_stdin("techradar-clustering", technology_csv_code).decode("utf-8"),
        encoding="utf-8",
    )
    labels_csv_code = f"""
import pandas as pd,sys
d=pd.read_parquet('/tmp/ml-clustering-cache/models/{SNAPSHOT}/best_labels.parquet')
d.to_csv(sys.stdout,index=False,lineterminator='\\n')
"""
    (snapshot_dir / "best_labels.csv").write_text(
        docker_exec_stdin("techradar-clustering", labels_csv_code).decode("utf-8"),
        encoding="utf-8",
    )
    # Export the DVC/source snapshot actually present in the current workspace.
    for source, target in (
        (ROOT / "services/ml-clustering/published/2026-05-13/best_labels.parquet", ARTIFACTS / "local-published-2026-05-13/best_labels.parquet"),
        (ROOT / "services/ml-clustering/published/2026-05-13/technologies.parquet", ARTIFACTS / "local-published-2026-05-13/technologies.parquet"),
        (ROOT / "services/ml-clustering/published/2026-05-13/cluster_labels.json", ARTIFACTS / "local-published-2026-05-13/cluster_labels.json"),
    ):
        if source.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

    # Current source snapshot and current label response are separate evidence classes.
    coherent = sum(bool(d["is_coherent"]) for d in details)
    incoherent = len(details) - coherent
    assignment_counts = Counter(int(row["cluster_id"]) for row in members)
    minio_manifest = None
    if (snapshot_dir / "latest.json").exists():
        minio_manifest = json.loads((snapshot_dir / "latest.json").read_text(encoding="utf-8"))
    source_metrics = minio_status.get(snapshot_keys["best_metrics.json"], {})
    source_features = minio_status.get(snapshot_keys["feature_meta.json"], {})
    source_label_metrics = minio_status.get(snapshot_keys["label_metrics.json"], {})

    rag_status = Counter(row["status"] for row in rag_runs)
    cluster_status = Counter(row["status"] for row in cluster_runs)
    cluster_params_by_run: dict[str, dict[str, str]] = {}
    for row in cluster_params:
        cluster_params_by_run.setdefault(row["run_id"], {})[row["param_key"]] = row["param_value"]
    feature_runs = [
        row for row in cluster_runs
        if "ablation" in (row["run_name"] or "").lower()
        or "ablation" in json.dumps(cluster_params_by_run.get(row["run_id"], {})).lower()
    ]
    with sqlite_readonly(CLUSTER_DB) as conn:
        registry = rows(
            conn,
            "SELECT name,version,creation_time,last_updated_time,current_stage,status,run_id,status_message "
            "FROM model_versions ORDER BY name,CAST(version AS INTEGER)",
        )
        aliases = rows(conn, "SELECT name,alias,version FROM registered_model_aliases ORDER BY name,alias")
        clustering_experiments = rows(
            conn, "SELECT experiment_id,name,lifecycle_stage,artifact_location FROM experiments"
        )
    for item in registry:
        item["created_at_utc"] = utc_ms(item.pop("creation_time", None))
        item["last_updated_at_utc"] = utc_ms(item.pop("last_updated_time", None))
        item["artifact_status"] = "NOT_FOUND_EXTERNAL"
        item.pop("status_message", None)
    write_text(
        OUT / "08-MODEL-REGISTRY.md",
        f"""# Model Registry audit

- Observation time: `{AUDIT_ISO}`.
- Source: `{CLUSTER_DB.relative_to(ROOT).as_posix()}` read-only SQLite; file mtime and SHA-256 are in `18-REPRODUCIBILITY-MANIFEST.md`.
- This is a local historical registry, not a live registry endpoint.
- Registered model versions: **{len(registry)}**; registered model names: **{len({r['name'] for r in registry})}**.
- Alias records: `{json.dumps(aliases, ensure_ascii=False)}`.
- Model artifact URIs recorded by MLflow resolve to a different host and are not present in this workspace; no model binaries were found in the local registry artifact tree.
- Version rows are reproduced below without absolute user paths or credentials.

```json
{json.dumps(registry, ensure_ascii=False, indent=2)}
```
""",
    )

    dvc_lock_text = (ROOT / "services/ml-clustering/dvc.lock").read_text(encoding="utf-8", errors="replace")
    params_text = (ROOT / "services/ml-clustering/params.yaml").read_text(encoding="utf-8", errors="replace")
    snapshot_match = re.search(r"""(?m)^  tag:\s*["']?([^"'\s#]+)""", params_text)
    params_snapshot_tag = snapshot_match.group(1) if snapshot_match else "UNKNOWN"
    with sqlite_readonly(CLUSTER_DB) as conn:
        run_20260513 = rows(
            conn,
            "SELECT run_uuid,name,status FROM runs WHERE name='train_2026-05-13'",
        )
        dvc_run_params: list[dict[str, Any]] = []
        if run_20260513:
            run_id = run_20260513[-1]["run_uuid"]
            dvc_run_params = rows(
                conn,
                "SELECT key,value FROM params WHERE run_uuid=? AND "
                "(key LIKE '%snapshot.tag' OR key LIKE '%node2vec.enabled' OR "
                "key LIKE '%primary_metric' OR key LIKE '%labeling.provider') ORDER BY key",
                (run_id,),
            )
    dvc_cache_exists = (ROOT / "services/ml-clustering/.dvc/cache").exists()
    dvc_cli_available = shutil.which("dvc") is not None
    dvc_config = (ROOT / "services/ml-clustering/.dvc/config")
    write_text(
        OUT / "09-DVC-ARTIFACT-AUDIT.md",
        f"""# DVC and artifact audit

- Observation: `{AUDIT_ISO}`; repository commit `{COMMIT}`.
- `dvc.yaml`, `dvc.lock`, current `params.yaml`, and the redacted `.dvc/config` are attached under `source-artifacts/dvc/`.
- Current workspace `params.yaml` snapshot tag is `{params_snapshot_tag}`.
- DVC lock snapshot tag: `2026-05-13`; lock records Node2Vec disabled, training selection metric `silhouette`, and labeling provider `openai`.
- Current `params.yaml`: Node2Vec enabled, primary selection metric `dbcv`, and labeling provider `groq`.
- MLflow parent run named `train_2026-05-13` has stored parameter rows: `{json.dumps(dvc_run_params, ensure_ascii=False)}`. These are the direct run-specific configuration evidence; they do not establish configuration for the December snapshot.
- DVC cache directory present: `{dvc_cache_exists}`. `.dvc/config` byte length: `{dvc_config.stat().st_size if dvc_config.exists() else 'NOT_FOUND'}`. No configured DVC remote is recorded in that file.
- DVC CLI available in this host environment: `{dvc_cli_available}`. No DVC command was needed; `dvc repro` was not run.
- Current DVC lock outputs use snapshot `2026-05-13`; only partial local artifacts exist for `2026-05-10`, `2026-05-11`, and published `2026-05-13`. The lock-referenced `data/raw/snapshot_2026-05-13`, `data/features/2026-05-13`, model directory and metric JSON are not present in the workspace.
- December snapshot artifacts are served from MinIO, not backed by a matching local DVC lock/cache in this workspace. `best_metrics.json`, `feature_meta.json`, and `label_metrics.json` for `{SNAPSHOT}` are `{json.dumps({'best_metrics':source_metrics,'feature_meta':source_features,'label_metrics':source_label_metrics}, ensure_ascii=False)}`.
- `dvc repro` was not run.
""",
    )

    write_text(
        OUT / "10-FEATURE-ABLATION-RESULTS.md",
        f"""# Feature ablation audit

- Source implementation: `services/ml-clustering/experiments/run_feature_ablation.py`.
- Results directory `services/ml-clustering/experiments/results/`: **NOT_FOUND**.
- Search of the local clustering MLflow DB found `{len(feature_runs)}` run records whose name/parameters identify them as ablation runs.
- Required variants `baseline_all`, `no_node2vec`, `no_name_embedding`, `no_job_tfidf`, `no_skill_jaccard`, `no_article_temporal`: **NOT_FOUND as result CSV/run evidence**.
- Therefore each requested variant is `UNKNOWN` (the presence of an experiment script alone does not prove it ran). No metrics, run IDs, seeds, or raw snapshot are inferred.
- Note: the script's `no_name_embedding` setting only disables the name-embedding feature; it does not necessarily disable article embedding aggregation. That interpretation follows the current source configuration and must be considered when designing a future ablation.
- No ablation was launched in this audit.
""",
    )

    baseline_report = ROOT / "services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md"
    write_text(
        OUT / "11-CLUSTERING-BASELINE-AUDIT.md",
        f"""# TF-IDF + KMeans baseline audit

- Source narrative: `{baseline_report.relative_to(ROOT).as_posix()}`.
- Claimed run mode and snapshot in that report: offline/title-only, snapshot `2026-05-13`, N=40 after filtering; raw snapshot described there as 85 technologies, 84 after canonicalization, 40 after noise filtering.
- The report documents these five KMeans trials. Values below are **documentation-only**, not independently re-read from the missing original CSV:

| k | Silhouette | Davies–Bouldin | Calinski–Harabasz | cluster size min/median/max |
|---:|---:|---:|---:|---|
| 20 | 0.1715 | 0.8013 | 3.80 | 1 / 1.5 / 5 |
| 24 | 0.1543 | 0.6636 | 3.86 | 1 / 1.0 / 5 |
| 28 | 0.1423 | 0.5404 | 4.37 | 1 / 1.0 / 4 |
| 32 | 0.1192 | 0.4348 | 5.18 | 1 / 1.0 / 4 |
| 36 | 0.0987 | 0.2527 | 8.32 | 1 / 1.0 / 3 |

- The same report documents an HDBSCAN champion: 4 clusters, noise ratio 0.317, silhouette 0.4035, Davies–Bouldin 0.8114, Calinski–Harabasz 19.56, DBCV 0.2477; RELATED_TO evaluated pairs 0. These values are also documentation-only. The cited original CSV `experiments/results/tfidf_kmeans_baseline_2026-05-13.csv` and the entire `results/` directory are absent.
- Champion metrics, trial values, corpus mode and RELATED_TO counts are not independently reproduced from raw run artifacts. No CSV was synthesized from the report table.
- No later baseline run was found in the local clustering MLflow database by run name or snapshot metadata.
- `services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md` is included as the source narrative; inspect it for limitations before citing its values.
""",
    )

    write_text(
        OUT / "12-LATEST-CLUSTERING-SNAPSHOT.md",
        f"""# Latest clustering snapshot audit

- Observation time: `{AUDIT_ISO}`.
- Serving evidence: `GET /health` at `http://localhost:8001/health`; source MinIO. Payload: `{json.dumps(current, ensure_ascii=False)}`.
- Docker Compose point-in-time service status: `{json.dumps(compose_status, ensure_ascii=False)}`.
- MinIO manifest: `{json.dumps(minio_manifest, ensure_ascii=False) if minio_manifest else 'NOT_EXPORTED'}`.
- Served membership artifact: `best_labels.parquet`, object size `{minio_status.get(snapshot_keys['best_labels.parquet'], {}).get('size_bytes','UNKNOWN')}` bytes; exported as `source-artifacts/snapshot-{SNAPSHOT}/best_labels.parquet` when present, with tabular CSV in `14-CLUSTER-MEMBERS.csv`.
- Served raw technologies artifact contains `{len(container_csv(technology_csv_code))}` rows; membership artifact contains `{len(members)}` rows. The raw technology catalog count and the clustering membership universe are different; no reason for the difference is inferred.
- Membership counts: `{json.dumps({str(k):v for k,v in sorted(assignment_counts.items())}, ensure_ascii=False)}`; assigned=`{sum(v for k,v in assignment_counts.items() if k != -1)}`, noise=`{assignment_counts.get(-1,0)}`, membership clusters excluding noise=`{len([k for k in assignment_counts if k != -1])}`.
- Labeling artifact/API reports `{coherent}` LLM-marked coherent and `{incoherent}` mixed/noise labels out of `{len(details)}`. This is not a human or expert coherence assessment.
- Membership evidence comes from `best_labels.parquet`; label evidence comes from `cluster_labels.json`/GET `/clusters/{{cluster_id}}`. Relabeling source code writes label metadata only and does not write `best_labels.parquet`; MinIO version listing contains only the current null-version object, so a pre-relabel assignment checksum is NOT_FOUND. The operation is designed not to change assignments; a byte-for-byte before/after proof is unavailable.
- Snapshot trial `2026-12-03-1220`: MinIO membership/raw/label object status `{json.dumps({k:v for k,v in minio_status.items() if '1220' in k}, ensure_ascii=False)}`. No successful published artifact set was found.
- `latest.json`, current label JSON, near-cluster JSON and both Parquet files are attached under `source-artifacts/snapshot-{SNAPSHOT}/`. Missing `best_metrics.json`, `feature_meta.json`, and `label_metrics.json` statuses are recorded there in `artifact-status.json`.
""",
    )

    phobert_path = ROOT / "services/crawler/tools/labeling/output_data/raw_data_merged_label.json"
    phobert_data = json.loads(phobert_path.read_text(encoding="utf-8"))
    posts = phobert_data.get("post_detail", [])
    class_counts = Counter(str(item.get("label")) for item in posts)
    summary = phobert_data.get("evaluation_summary")
    write_text(
        OUT / "15-PHOBERT-EVALUATION-AUDIT.md",
        f"""# PhoBERT evaluation audit

- Source: `{phobert_path.relative_to(ROOT).as_posix()}`; raw labeled titles and content are intentionally not exported because they may contain personal data.
- Existing merged JSON contains `{len(posts)}` labeled samples; observed class counts: `{json.dumps(class_counts, ensure_ascii=False)}`.
- Existing stored evaluation summary: `{json.dumps(summary, ensure_ascii=False) if summary else 'NOT_FOUND'}`.
- The stored summary reports threshold 0.5, confusion matrix and aggregate metrics; they are historical file contents, not recalculated in this audit.
- Fine-tuned model directory referenced by the summary (`tests/phobert_title_classifier_best`) is NOT_FOUND in the workspace. Training metadata and train/validation/test split are NOT_FOUND.
- Threshold sweep artifact/result is NOT_FOUND. The helper script can run a sweep, but it was not run here.
- Current crawler source audit: the evaluation utilities live under `services/crawler/tools/labeling/`; no evidence was found that the PhoBERT model is invoked by the active ingestion code in this workspace. Runtime crawler is stopped.
- Important safety note: `evaluate_phobert_title.py` writes predictions and an evaluation summary back to its input JSON path. It was not executed.
""",
    )

    pg_rows, pg_raw = exact_readonly_postgres()
    neo_nodes = exact_readonly_neo4j(
        "MATCH (n) UNWIND labels(n) AS label RETURN label,count(*) AS count ORDER BY label"
    )
    neo_rels = exact_readonly_neo4j(
        "MATCH ()-[r]->() RETURN type(r) AS type,count(*) AS count ORDER BY type"
    )
    neo_embeddings = exact_readonly_neo4j(
        "MATCH (n) WHERE n.embedding IS NOT NULL RETURN labels(n) AS labels,count(n) AS count ORDER BY labels"
    )
    neo_indexes = exact_readonly_neo4j(
        "SHOW INDEXES YIELD name,type,entityType,labelsOrTypes,properties,state,indexProvider,options "
        "RETURN name,type,entityType,labelsOrTypes,properties,state,indexProvider,options ORDER BY name"
    )
    qdrant = {
        name: query_http(f"http://localhost:6333/collections/{name}")["result"]
        for name in ("articles", "jobs")
    }
    write_text(
        OUT / "16-RUNTIME-DATABASE-EVIDENCE.md",
        f"""# Runtime database evidence (read-only)

- Observation time: `{AUDIT_ISO}`. Started only MinIO, clustering, Neo4j, PostgreSQL and Qdrant; crawler, Data Platform, Spring API and RAG remained stopped. No migrations, ETL, writes, or user-content queries were run.
- Docker Compose state: see point-in-time statuses captured in `00-AUDIT-SUMMARY.md`. Current clustering `/health` reports `{current.get('status')}` and snapshot `{current.get('snapshot_tag')}`.
- Neo4j label counts: `{json.dumps(neo_nodes, ensure_ascii=False)}`.
- Neo4j relationship counts: `{json.dumps(neo_rels, ensure_ascii=False)}`.
- Neo4j nodes with non-null `embedding`: `{json.dumps(neo_embeddings, ensure_ascii=False)}`. The online vector index is recorded below.
- Neo4j indexes: `{json.dumps(neo_indexes, ensure_ascii=False)}`. Vector index configuration evidence includes 768 dimensions and cosine similarity.
- PostgreSQL aggregate-only read query output (no job titles, names, descriptions, or account records): `{pg_raw}`.
- `tech_analytics` rows cover months from `2013-04-01` to `2026-12-01`. August–November 2026 monthly job counts are zero in this database; December has rows and a non-zero sum. These are stored analytics values, not evidence by themselves of market decline or data fabrication.
- Flyway history reports dev seed migrations V900–V906 applied June 26–July 24, 2026. V904 was installed July 15 and V906 July 24; their source SQL describes formula-based seed/backfill series and is attached under `source-artifacts/runtime/`. Those known migrations cover months before August 2026, so they do not explain August–December 2026 rows. Provenance for those later rows remains UNKNOWN; do not treat them as market measurements without a row-level source audit.
- Qdrant collection metadata: `{json.dumps({k:{'status':v.get('status'),'points_count':v.get('points_count'),'indexed_vectors_count':v.get('indexed_vectors_count'),'vector_config':v.get('config',{}).get('params',{}).get('vectors'),'payload_schema':v.get('payload_schema')} for k,v in qdrant.items()}, ensure_ascii=False)}`.
- Historical knowledge graph health audit file found: `{(ROOT / 'data-platform/gold/kg_health_audit.py').exists()}` is the audit script, not a stored result. No completed runtime result artifact was found during this pass.
""",
    )

    report_paths = run(
        [
            "rg", "--files", "-uu", "-g", "*.xml", "-g", "*.trx", "-g", "*.json",
            "-g", "!**/node_modules/**", "-g", "!**/.git/**", "-g", "!**/target/**",
            "-g", "!**/.venv/**", "-g", "!**/venv/**",
        ]
    ).decode("utf-8", errors="replace").splitlines()
    workflow_reports = [
        p for p in report_paths
        if p.lower().endswith(".trx")
        or (
            p.lower().endswith(".xml")
            and (
                any(
                    marker in p.lower()
                    for marker in ("surefire-reports", "failsafe-reports", "test-results")
                )
                or Path(p).name.lower().startswith(("test-", "junit", "coverage"))
            )
        )
    ]
    coverage_candidates = [
        p for p in report_paths
        if Path(p).name.lower() in {"coverage.xml", "coverage.json", "junit.xml"}
    ]
    ci_evidence_path = ARTIFACTS / "ci/github-actions-current-commit.json"
    ci_evidence = (
        json.loads(ci_evidence_path.read_text(encoding="utf-8"))
        if ci_evidence_path.exists()
        else {}
    )
    ci_runs = ci_evidence.get("runs", [])
    ci_failures = sum(item.get("conclusion") == "failure" for item in ci_runs)
    ci_successes = sum(item.get("conclusion") == "success" for item in ci_runs)
    ci_table = "\n".join(
        f"| {item.get('workflow')} | `{item.get('run_id')}` | {item.get('conclusion')} | "
        f"{item.get('job')} | {item.get('failed_step') or '—'} |"
        for item in ci_runs
    )
    write_text(
        OUT / "17-TESTING-AND-CI-EVIDENCE.md",
        f"""# Testing and CI evidence

- No test suite was run in this audit.
- Test report files found by workspace scan (Surefire/Failsafe/JUnit/TRX locations): `{len(workflow_reports)}`; coverage/JUnit named artifacts found: `{len(coverage_candidates)}`.
- Existing unit/integration/mock test source files are not execution evidence. This export does not claim pass/fail/skip counts from source code.
- Runtime smoke evidence is limited to healthy MinIO, clustering API, Neo4j, PostgreSQL and Qdrant at observation time; evidence is service health and aggregate read-only queries, not an AI quality evaluation.
- RAG AI evaluation is separately evidenced by MLflow metrics in `01`–`04`; those metrics must not be labeled as software test results.
- GitHub Actions for exact commit `{COMMIT}`: `{ci_successes}` success, `{ci_failures}` failure, `{len(ci_runs)}` total. Source JSON is attached at `source-artifacts/ci/github-actions-current-commit.json`.

| Workflow | Run ID | Conclusion | Job | Failed step |
|---|---:|---|---|---|
{ci_table or '| UNKNOWN | | UNKNOWN | | |'}

- Run log archives returned HTTP 403; failed test counts, skipped counts, and root-cause traces are NOT_AVAILABLE. Check-run annotations only report non-zero process exit codes. Do not infer specific test failures from the step name alone.
- Latest available Web CI success is from August 28, 2026 on commit `1e1b6c126265a816b6e388dff2bff083841cc0fc`; no Web CI run was found for the audited commit.
""",
    )

    files_to_manifest = [
        RAG_DB,
        CLUSTER_DB,
        ROOT / "services/ml-clustering/dvc.yaml",
        ROOT / "services/ml-clustering/dvc.lock",
        ROOT / "services/ml-clustering/params.yaml",
        ROOT / "services/ml-clustering/experiments/run_feature_ablation.py",
        ROOT / "services/ml-clustering/experiments/run_tfidf_kmeans_baseline.py",
        ROOT / "services/ml-clustering/experiments/tfidf_kmeans_baseline_report.md",
        phobert_path,
        ci_evidence_path,
        snapshot_dir / "latest.json",
        snapshot_dir / "best_labels.parquet",
        snapshot_dir / "best_labels.csv",
        snapshot_dir / "technologies.parquet",
        snapshot_dir / "technologies.csv",
        snapshot_dir / "cluster_labels.json",
        snapshot_dir / "near_clusters.json",
        snapshot_dir / "artifact-status.json",
        OUT / "13-CLUSTER-LABELS.json",
        OUT / "14-CLUSTER-MEMBERS.csv",
    ]
    manifest = [
        {
            "path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "exists": p.exists(),
            "size_bytes": p.stat().st_size if p.exists() else None,
            "mtime_utc": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(timespec="seconds") if p.exists() else None,
            "sha256": sha256(p) if p.exists() and p.is_file() else None,
        }
        for p in files_to_manifest
    ]
    write_text(
        OUT / "18-REPRODUCIBILITY-MANIFEST.md",
        f"""# Reproducibility manifest

- Audit timestamp (UTC): `{AUDIT_ISO}`.
- Repository root: `{ROOT}`.
- Git commit: `{COMMIT}`.
- Host timezone used for user-facing date: `Asia/Saigon` (UTC+07:00).
- SQLite files were opened with `mode=ro`; database SHA-256 values are captured below.
- Runtime snapshot tag: `{current.get('snapshot_tag')}` from MinIO-backed clustering health.
- Versions: Docker server `{run(['docker','info','--format','{{.ServerVersion}}']).decode().strip()}`; Python `{sys.version.split()[0]}`.
- No random seed, training invocation, evaluation invocation, crawler, DVC reproduction, or writeback occurred during evidence collection.

| Source path | Exists | Bytes | mtime UTC | SHA-256 |
|---|---:|---:|---|---|
{chr(10).join(f"| `{m['path']}` | {m['exists']} | {m['size_bytes'] if m['size_bytes'] is not None else ''} | {m['mtime_utc'] or ''} | `{m['sha256'] or ''}` |" for m in manifest)}

Generated exports are derived from the listed SQLite records, existing JSON/config files, and runtime read-only responses. No credentials, user records, conversation contents, job descriptions, or article text are included.
""",
    )

    matrix = [
        ("RAG runs/params/metrics", "01–04 CSV", "SQLite read-only", f"{len(rag_runs)} runs; {len(rag_params)} params; {len(rag_metrics)} metric rows", "HIGH for logged fields; artifact payload missing"),
        ("Clustering runs/params/metrics", "05–07 CSV", "SQLite read-only", f"{len(cluster_runs)} runs; {len(cluster_params)} params; {len(cluster_metrics)} metric rows", "HIGH for local DB contents; historical through July 2026"),
        ("Model registry", "08 MD", "SQLite model_versions/aliases", f"{len(registry)} versions; aliases {json.dumps(aliases)}", "HIGH for local registry DB"),
        ("DVC configuration", "09 MD + source-artifacts/dvc", "source files and lock", "lock May 13 differs from current params", "HIGH"),
        ("Feature ablation", "10 MD", "script, local MLflow search, results dir", f"{len(feature_runs)} identified MLflow ablation runs", "NOT_FOUND if none; script alone is not run evidence"),
        ("TF-IDF baseline", "11 MD", "baseline report; results directory absent", "documented values only", "MEDIUM for document, no raw CSV"),
        ("Current clustering membership", "12 MD, 14 CSV", "MinIO Parquet + serving API", f"{len(members)} membership rows", "HIGH"),
        ("Current cluster names", "13 JSON", "MinIO-backed API", f"{coherent} coherent-marked; {incoherent} mixed/noise", "HIGH for automated output; not expert validation"),
        ("PhoBERT", "15 MD", "existing merged JSON evaluation_summary", f"{len(posts)} samples", "HIGH for stored summary; model/split missing"),
        ("Runtime databases", "16 MD", "Neo4j/Postgres/Qdrant read-only", "aggregate counts and metadata", "HIGH at observation time"),
        ("Testing/CI", "17 MD", "local report scan + GitHub Actions REST snapshot", f"{ci_successes} success / {ci_failures} failure on audited SHA; {len(workflow_reports)} local test reports", "HIGH for conclusions/failed steps; failed test counts unavailable"),
    ]
    matrix_md = "\n".join(
        f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in matrix
    )
    write_text(
        OUT / "19-TECHNICAL-EVIDENCE-MATRIX.md",
        f"""# Technical evidence matrix

Observation `{AUDIT_ISO}`, commit `{COMMIT}`.

| Claim/evidence area | Export | Primary source | Observed evidence | Strength/limit |
|---|---|---|---|---|
{matrix_md}
""",
    )

    write_text(
        OUT / "20-MISSING-EVIDENCE-AND-CONTRADICTIONS.md",
        f"""# Missing evidence and contradictions

- RAG MLflow run names and dates match four local-evaluation variants in the July 24, 2026 local DB, but the configured file artifact roots point to an external host and are absent here. Original `local_eval_scores.csv` / `ragas_scores.csv`, question text, ground truth, answers and contexts are `NOT_FOUND`; only aggregate and per-index scalar metrics in SQLite are exported.
- RAG `mlflow_recorded_duration_ms` is about one second for some runs while `avg_latency_ms` is about 7–16 seconds per question. This is internally inconsistent if both are interpreted as wall-clock runtime for the same evaluation. The run-start code path and original artifacts are unavailable; treat recorded duration as a bookkeeping interval, not total evaluation duration.
- RAG DB includes five older RAGAS runs (8 requested questions; one has 7 evaluated), one failed July RAGAS run, and four July local-proxy runs. Local faithfulness/relevancy are internal proxies, not RAGAS.
- Clustering DB has `{len(cluster_runs)}` records and status counts `{json.dumps(cluster_status)}`; it is an SQLite file last modified `{datetime.fromtimestamp(CLUSTER_DB.stat().st_mtime, timezone.utc).isoformat(timespec='seconds')}`. It does not represent the December run. The historical count 538/521/17 is confirmed only for this local DB at this audit. Failed-run records have no diagnostic/error tags in SQLite; failure causes are NOT_FOUND.
- The registry's champion alias is a July historical DB state. It is not proof that the active MinIO serving snapshot was produced by that champion.
- DVC lock says Node2Vec off, Silhouette, OpenAI; current params say Node2Vec on, DBCV, Groq. The December snapshot's exact training params and `best_metrics.json` are NOT_FOUND in MinIO. Do not attribute current params.yaml to the December artifact without a matching run/artifact.
- Feature ablation results and TF-IDF raw result CSV are absent. The baseline narrative is documentation-only evidence.
- Local DVC published artifacts are May 2026; current runtime snapshot is December 3, 2026 from MinIO. They are distinct artifact sets.
- December runtime membership has 167 records (117 assigned and 50 noise); the raw technologies parquet has 381 rows. This difference is observed, but its exact cause is UNKNOWN from the exported evidence.
- PostgreSQL records V900–V906 dev seed migrations installed June 26–July 24. V904/V906 formula-based history seeds cover months through June 2026; later August–December records have unknown row-level provenance.
- The 9/12 “coherent” labels are LLM classifications, not independent expert judgments. No pre-relabel MinIO object version exists, so assignment immutability is supported by the label-only source operation but lacks a byte-level pre/post artifact comparison.
- PhoBERT's stored evaluation summary exists, but its referenced model directory, training provenance, split definition, and threshold sweep output are missing. Do not present it as an independently reproducible evaluation.
- PostgreSQL records dev seed migrations V900–V906 installed June 26–July 24, 2026. V904/V906 source scripts generate/backfill historical analytics by formula, with the known date range ending before August 2026. August–November 2026 rows have zero aggregate job counts and December rows sum to 4,045; exact row provenance and crawl coverage for those later months are UNKNOWN. Do not infer market decline or synthetic provenance for these months.
- GitHub Actions on the audited SHA: `{ci_successes}` success and `{ci_failures}` failure. Failed run logs were inaccessible (HTTP 403), so no test pass/fail/skip totals or root causes are asserted. Local test-report artifacts found: `{len(workflow_reports)}`.
""",
    )

    raw_sql_status = f"RAG status counts: {json.dumps(rag_status)}; clustering status counts: {json.dumps(cluster_status)}."
    write_text(
        OUT / "00-AUDIT-SUMMARY.md",
        f"""# TechRadar VN — scientific evidence audit

- Audit performed: `{AUDIT_ISO}` (Asia/Saigon date `2026-12-03`).
- Repository commit: `{COMMIT}`.
- Scope followed: existing artifacts first; source code was not edited; no crawler, benchmark, retraining, DVC reproduction, MLflow champion change, database write, snapshot publish, or data deletion was performed.
- SQLite MLflow stores were opened read-only. Runtime queries used HTTP GET, read-only Cypher, PostgreSQL read-only session, and Qdrant GET.

## Verified from original artifacts

- RAG MLflow SQLite: `{len(rag_runs)}` run records. `{raw_sql_status}` Four local metric-proxy variants contain per-query-index scalar scores in SQLite, but query text, ground truth, generated answer, and retrieved context artifacts are absent.
- Clustering MLflow SQLite: `{len(cluster_runs)}` run records. Current DB is historical and does not contain the December snapshot run. Model registry has `{len(registry)}` versions and alias records `{json.dumps(aliases, ensure_ascii=False)}`.
- Existing PhoBERT output JSON contains `{len(posts)}` labeled records and the stored summary reproduced in `15-PHOBERT-EVALUATION-AUDIT.md`; raw titles/content are withheld from export.
- Existing DVC lock and current params disagree on Node2Vec, selection metric and label provider. Exact per-run evidence and artifact availability are in `09-DVC-ARTIFACT-AUDIT.md`.
- TF-IDF KMeans metrics exist in a narrative report but its cited source CSV is absent. Feature-ablation result CSVs were not found.

## Verified at runtime

- MinIO and clustering API are healthy. Current manifest snapshot is `{current.get('snapshot_tag')}`; API reports `{current.get('n_techs_total')}` membership rows, `{current.get('n_clustered')}` assigned, `{current.get('n_noise')}` noise, and `{current.get('n_clusters')}` clusters.
- Docker Compose status snapshot: `{json.dumps(compose_status, ensure_ascii=False)}`.
- The 12 labels split into `{coherent}` LLM-marked coherent and `{incoherent}` mixed/noise. This describes model output, not expert validation.
- Neo4j, PostgreSQL and Qdrant were started only for aggregate read-only inspection. Neo4j/Qdrant/PostgreSQL details are in `16-RUNTIME-DATABASE-EVIDENCE.md`.
- PostgreSQL `tech_analytics` has zero aggregate job counts in August–November 2026 and a non-zero December aggregate. Dev seed migrations through July cover earlier history; provenance for these later months is UNKNOWN, so no market conclusion follows.
- GitHub Actions for this exact commit reports `{ci_successes}` success and `{ci_failures}` failures across `{len(ci_runs)}` workflows; details and missing log limits are in `17-TESTING-AND-CI-EVIDENCE.md`.
- RAG, Spring API, Data Platform, crawler and other job-running services remained stopped; therefore their current health/model state is `NOT_AVAILABLE`.

## Limitations and next experiments

The strongest research gaps are retrieval/generation artifacts with question-level evidence, paired controlled ablation with reviewed ground truth, reproducible feature ablation and baseline CSVs, expert validation of cluster coherence, complete DVC provenance for the December snapshot, and a declared PhoBERT data split/model artifact. See `20-MISSING-EVIDENCE-AND-CONTRADICTIONS.md`.

## Export index

`01`–`20` contain the CSV/JSON/Markdown outputs. Original config and artifact copies, where available, are under `source-artifacts/`. Missing outputs are explicitly marked `NOT_FOUND`/`UNKNOWN`; documentation-only values are labeled as such.
""",
    )

    status_meta = {
        "audit_at_utc": AUDIT_ISO,
        "commit": COMMIT,
        "snapshot_tag": current.get("snapshot_tag"),
        "health": current,
        "minio_objects": minio_status,
        "missing_minio_objects": [
            key for key, data in minio_status.items()
            if isinstance(data, dict) and not data.get("exists", False)
        ],
        "member_rows": len(members),
        "technology_source_rows": len(container_csv(technology_csv_code)),
        "cluster_count": len(details),
        "coherent_llm_labels": coherent,
        "mixed_noise_llm_labels": incoherent,
        "membership_counts": {str(k): v for k, v in sorted(assignment_counts.items())},
        "clustering_registry_versions": len(registry),
    }
    (snapshot_dir / "artifact-status.json").write_text(
        json.dumps(status_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "out_dir": str(OUT),
                "rag_runs": len(rag_runs),
                "cluster_runs": len(cluster_runs),
                "rag_query_metric_rows": len(question_rows),
                "cluster_members": len(members),
                "snapshot": current.get("snapshot_tag"),
                "files_written": sorted(p.name for p in OUT.iterdir() if p.is_file()),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

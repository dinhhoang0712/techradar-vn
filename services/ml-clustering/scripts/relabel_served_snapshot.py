"""Re-run only LLM cluster labeling for the snapshot currently served by MinIO.

Use this recovery command when clustering labels fail but the already published
membership artifact is valid. It avoids repeating snapshot extraction, feature
generation, and clustering.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import time
from pathlib import Path

from conf.config import DATA_DIR, load_params
from src.labeling.llm_labeler import (
    ClusterLabel,
    _normalize_domain,
    call_gemini,
    render_prompt,
    save_cluster_labels,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-tag", required=True)
    parser.add_argument("--delay-seconds", type=float, default=1.0)
    args = parser.parse_args()

    from app.store import _get_minio_settings, _local_path, _write_minio_json, get_store

    store = get_store()
    if not store.data_available:
        raise RuntimeError("Clustering store has no data; refusing to publish labels.")
    if store.tag != args.expected_tag:
        raise RuntimeError(
            f"Served snapshot changed: expected {args.expected_tag}, got {store.tag}."
        )

    params = load_params().labeling
    settings = _get_minio_settings()
    if not settings:
        raise RuntimeError("MinIO is required to persist served-snapshot labels.")

    prompt_path = Path(__file__).parents[1] / "src" / "labeling" / "prompts" / "cluster_label.txt"
    labels: dict[int, ClusterLabel] = {}
    previous = {int(cid): info for cid, info in store.cluster_labels.items()}
    cluster_ids = sorted(cid for cid in previous if cid != -1)

    for index, cluster_id in enumerate(cluster_ids, start=1):
        info = previous[cluster_id]
        sample_techs = [str(name) for name in info.get("sample_techs", [])]
        if not sample_techs:
            sample_techs = list(store.cluster_to_techs.get(cluster_id, []))[: params.max_members_in_prompt]
        if not sample_techs:
            raise RuntimeError(f"Cluster {cluster_id} has no member names; refusing to label it.")

        prompt = render_prompt(
            prompt_path,
            cluster_id=cluster_id,
            n_members=int(info.get("member_count", len(store.cluster_to_techs.get(cluster_id, [])))),
            top_members=sample_techs[: params.max_members_in_prompt],
        )
        data = call_gemini(prompt, params, cache_dir=params.cache_dir)
        coherent = data.get("is_coherent")
        confidence = float(data["confidence"])
        if not isinstance(coherent, bool):
            raise ValueError(f"Cluster {cluster_id}: model output omitted boolean is_coherent.")
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(f"Cluster {cluster_id}: confidence outside [0, 1].")
        label = str(data["label"]).strip()
        label_en = str(data["label_en"]).strip()
        description = str(data["description"]).strip()
        if not label or not label_en or not description:
            raise ValueError(f"Cluster {cluster_id}: model returned an empty label or description.")
        domain = _normalize_domain(str(data["domain"]).strip(), cluster_id)
        outliers = [str(name) for name in data.get("outliers", []) if str(name) in sample_techs]

        labels[cluster_id] = ClusterLabel(
            cluster_id=cluster_id,
            label=label,
            label_en=label_en,
            description=description,
            domain=domain,
            confidence=confidence,
            is_coherent=coherent,
            coherence_reason=str(data.get("coherence_reason", "")),
            outliers=outliers,
            member_count=int(info.get("member_count", len(store.cluster_to_techs.get(cluster_id, [])))),
            sample_techs=sample_techs,
        )
        print(
            f"[{index}/{len(cluster_ids)}] cluster={cluster_id} "
            f"coherent={coherent} confidence={confidence:.2f} label={label}"
        )
        if args.delay_seconds > 0 and index < len(cluster_ids):
            time.sleep(args.delay_seconds)

    if len(labels) != len(cluster_ids):
        raise RuntimeError(f"Expected {len(cluster_ids)} labels, generated {len(labels)}.")

    local_path = DATA_DIR / "labels" / store.tag / "cluster_labels.json"
    save_cluster_labels(labels, local_path)
    payload = {str(cid): dataclasses.asdict(label) for cid, label in sorted(labels.items())}
    rel_path = f"labels/{store.tag}/cluster_labels.json"
    _write_minio_json(settings, rel_path, payload)

    # AppStore reads through this cache path before downloading from MinIO.
    # Refresh it as well so the next container start cannot load the stale labels.
    cache_path = Path(_local_path(settings.get("cache_dir", ""), rel_path))
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    coherent_count = sum(1 for item in labels.values() if item.is_coherent)
    print(
        f"Published labels for snapshot={store.tag}: "
        f"{len(labels)} clusters, {coherent_count} coherent."
    )


if __name__ == "__main__":
    main()

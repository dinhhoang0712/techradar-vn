"""Run the existing Data Platform KG audit using read-only Neo4j sessions.

This script is intended to be copied into the isolated data-platform image and
run against the local Neo4j service. It reports aggregate counts only.
"""

from __future__ import annotations

import json

import gold.kg_health_audit as audit
from common.db import get_neo4j_driver
from config import get_settings
from neo4j import READ_ACCESS


class ReadOnlyDriver:
    def __init__(self, driver):
        self._driver = driver

    def session(self, *args, **kwargs):
        kwargs["default_access_mode"] = READ_ACCESS
        return self._driver.session(*args, **kwargs)

    def close(self):
        self._driver.close()


def main() -> None:
    def read_only_driver(settings):
        return ReadOnlyDriver(get_neo4j_driver(settings))

    audit.get_neo4j_driver = read_only_driver
    result = audit.run(get_settings())

    # Keep a compact, non-identifying review sample: labels and relationship property
    # keys only. No node IDs, names, titles, descriptions, or property values are emitted.
    rel_types = ("MENTIONS", "REQUIRES", "POSTED_BY", "USES", "RELATED_TO")
    relationship_samples = []
    driver = read_only_driver(get_settings())
    try:
        with driver.session() as session:
            for rel_type in rel_types:
                rows = session.run(
                    f"MATCH (a)-[r:{rel_type}]->(b) "
                    "RETURN labels(a) AS source_labels, labels(b) AS target_labels, "
                    "keys(r) AS relationship_property_keys LIMIT 3"
                ).data()
                for index, row in enumerate(rows, start=1):
                    relationship_samples.append(
                        {
                            "relationship_type": rel_type,
                            "sample_id": f"{rel_type}-{index:02d}",
                            "source_labels": row["source_labels"],
                            "target_labels": row["target_labels"],
                            "relationship_property_keys": row["relationship_property_keys"],
                            "provenance_class": "UNKNOWN_PROVENANCE",
                            "review_status": "PENDING",
                        }
                    )
    finally:
        driver.close()

    report = {
        "method": "existing kg_health_audit.py; Neo4j READ_ACCESS sessions",
        "unknown_relationship_types": [
            {"rel_type": row["rel_type"], "count": row["cnt"]} for row in result["unknown_relationship_types"]
        ],
        "orphan_node_counts": result["orphan_nodes"],
        "technology_property_coverage": result["tech_property_coverage"],
        "duplicate_case_name_groups": len(result["duplicate_case_names"]),
        "garbage_job_candidates": len(result["garbage_jobs"]),
        "company_near_duplicate_groups": len(result["company_near_duplicates"]),
        "relationship_review_samples": relationship_samples,
        "sensitive_entity_names_exported": False,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

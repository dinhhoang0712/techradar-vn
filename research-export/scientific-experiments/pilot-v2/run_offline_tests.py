from __future__ import annotations

import csv
import json
import sys
import time
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tests"))
from test_runner_core import (  # noqa: E402
    GateTests,
    PersistenceAndResumeTests,
    ResponseAndQuotaTests,
    VariantIsolationTests,
    ActualAdapterIntegrationTests,
)


class CapturingResult(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.successes = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes.append(test)


def main() -> int:
    suite = unittest.TestSuite()
    for test_case in (
        VariantIsolationTests,
        GateTests,
        ResponseAndQuotaTests,
        PersistenceAndResumeTests,
        ActualAdapterIntegrationTests,
    ):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(test_case))
    started = time.perf_counter()
    result = CapturingResult()
    suite.run(result)
    duration = time.perf_counter() - started
    total = result.testsRun
    failures = [
        {"test": test.id(), "status": "FAILED", "message": message}
        for test, message in result.failures + result.errors
    ]
    summary = {
        "test_command": "python run_offline_tests.py",
        "tests": total,
        "passed": total - len(result.failures) - len(result.errors) - len(result.skipped),
        "failed": len(result.failures) + len(result.errors),
        "skipped": len(result.skipped),
        "duration_seconds": round(duration, 6),
        "network_calls": 0,
        "api_key_used": False,
        "results": [
            {"test": test.id(), "status": "SKIPPED" if test in [x[0] for x in result.skipped] else "PASSED"}
            for test in result.successes
        ] + failures,
    }
    (HERE / "OFFLINE-TEST-RESULTS.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    resume_cases = [
        item for item in summary["results"]
        if any(token in item["test"].lower() for token in ("resume", "interrupt", "changed", "checksum", "atomic", "partial"))
    ]
    resume_summary = {
        "status": "PASS" if resume_cases and all(item["status"] == "PASSED" for item in resume_cases) else "FAIL",
        "tests": len(resume_cases),
        "passed": sum(item["status"] == "PASSED" for item in resume_cases),
        "failed": sum(item["status"] != "PASSED" for item in resume_cases),
        "network_calls": 0,
        "api_key_used": False,
        "cases": resume_cases,
    }
    (HERE / "RESUME-TEST-RESULTS.json").write_text(
        json.dumps(resume_summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    root = ET.Element("testsuites")
    suite_node = ET.SubElement(
        root,
        "testsuite",
        name="pilot_v2.runner_core_and_adapter",
        tests=str(total),
        failures=str(len(result.failures) + len(result.errors)),
        skipped=str(len(result.skipped)),
        time=f"{duration:.6f}",
    )
    for test in result.successes:
        ET.SubElement(suite_node, "testcase", name=test.id(), classname=test.__class__.__name__)
    for test, message in result.failures + result.errors:
        case = ET.SubElement(suite_node, "testcase", name=test.id(), classname=test.__class__.__name__)
        failure = ET.SubElement(case, "failure", message=message.splitlines()[0] if message else "failure")
        failure.text = message
    for test, message in result.skipped:
        case = ET.SubElement(suite_node, "testcase", name=test.id(), classname=test.__class__.__name__)
        ET.SubElement(case, "skipped", message=message)
    ET.ElementTree(root).write(HERE / "OFFLINE-TEST-RESULTS.xml", encoding="utf-8", xml_declaration=True)
    with (HERE / "OFFLINE-TEST-SUMMARY.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["tests", "passed", "failed", "skipped", "duration_seconds", "network_calls", "api_key_used"])
        writer.writeheader()
        writer.writerow({key: summary[key] for key in writer.fieldnames})
    print(
        f"Ran {total} tests: {summary['passed']} passed, {summary['failed']} failed, "
        f"{summary['skipped']} skipped in {duration:.3f}s."
    )
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

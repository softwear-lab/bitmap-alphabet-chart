#!/usr/bin/env python3
"""Opaque-box 4-tier E2E test runner for softwear-lab/bitmap-alphabet-chart.

Usage:
    python3 tests/e2e/run_e2e.py --tier {1,2,3,4,all} [--json-report <path>]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable, Dict, List

# Allow direct script invocation (`python3 tests/e2e/run_e2e.py`) without PYTHONPATH
_THIS_FILE = Path(__file__).resolve()
_TESTS_DIR = _THIS_FILE.parent.parent
if str(_TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(_TESTS_DIR))

from e2e.common import TestResult, format_results_table, summarize_results
from e2e.tier1_feature_coverage import run_tier1
from e2e.tier2_boundary_cases import run_tier2
from e2e.tier3_pairwise import run_tier3
from e2e.tier4_scenarios import run_tier4

TIER_RUNNERS: Dict[str, Callable[[], List[TestResult]]] = {
    "1": run_tier1,
    "2": run_tier2,
    "3": run_tier3,
    "4": run_tier4,
}


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run opaque-box 4-tier E2E tests for bitmap-alphabet-chart & machine-knitting-workspace."
    )
    parser.add_argument(
        "--tier",
        choices=("1", "2", "3", "4", "all"),
        default="all",
        help="Select test tier to execute (default: all).",
    )
    parser.add_argument(
        "--json-report",
        type=Path,
        default=None,
        help="Optional path to write a machine-readable JSON test report.",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    selected = ("1", "2", "3", "4") if args.tier == "all" else (args.tier,)

    results: List[TestResult] = []
    for tier_key in selected:
        results.extend(TIER_RUNNERS[tier_key]())

    print(format_results_table(results))

    summary = summarize_results(results)
    if args.json_report is not None:
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

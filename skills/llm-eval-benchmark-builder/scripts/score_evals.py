#!/usr/bin/env python3
'''Aggregate LLM evaluation results from a JSONL file, with optional baseline comparison.

Expected JSONL fields per line:
  {"id": "1", "category": "rag", "passed": true, "score": 1.0, "latency_ms": 420}
  `passed` must be a JSON boolean (true/false); strings such as "false" are rejected.
'''

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return ordered[idx]


def load_rows(path: Path) -> list[dict]:
    if path.is_dir():
        raise IsADirectoryError(f"Expected a file but found a directory: {path}")
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}: line {line_no}: invalid JSON ({exc.msg})") from exc
        if not isinstance(row, dict):
            raise ValueError(
                f"{path}: line {line_no}: each row must be a JSON object, "
                f"got {type(row).__name__}"
            )
        rows.append(row)
    return rows


def _number(row: dict, field: str, row_no: int) -> float:
    value = row.get(field)
    # bool is a subclass of int in Python, so float(True) == 1.0 would
    # silently pass; reject booleans explicitly.
    if isinstance(value, bool):
        raise ValueError(
            f"Row {row_no}: field '{field}' must be a number, got {value!r}"
        )
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Row {row_no}: field '{field}' must be a number, got {value!r}"
        ) from exc
    if not math.isfinite(result):
        raise ValueError(
            f"Row {row_no}: field '{field}' must be a finite number, got {value!r}"
        )
    return result


def _passed(row: dict, row_no: int) -> bool:
    """Return the row's pass flag; it must be a real JSON boolean.

    Strings such as "false" or "0" are truthy in Python and must never
    be counted as a pass, so any non-boolean value is a clear error.
    A missing field counts as not passed.
    """
    if "passed" not in row:
        return False
    value = row["passed"]
    if not isinstance(value, bool):
        raise ValueError(
            f"Row {row_no}: field 'passed' must be a boolean (true/false), got {value!r}"
        )
    return value


def summarize(rows: list[dict]) -> dict:
    total = len(rows)
    passed = sum(1 for i, r in enumerate(rows, start=1) if _passed(r, i))
    avg_score = sum(
        _number(r, "score", i) if "score" in r else (1.0 if _passed(r, i) else 0.0)
        for i, r in enumerate(rows, start=1)
    ) / total
    latencies = [
        _number(r, "latency_ms", i) for i, r in enumerate(rows, start=1) if "latency_ms" in r
    ]
    by_cat = defaultdict(lambda: {"total": 0, "passed": 0})
    for i, r in enumerate(rows, start=1):
        cat = r.get("category")
        if not isinstance(cat, str) or not cat.strip():
            cat = "uncategorized"
        by_cat[cat]["total"] += 1
        if _passed(r, i):
            by_cat[cat]["passed"] += 1
    return {
        "total": total,
        "passed": passed,
        "pass_rate": (passed / total) * 100.0,
        "avg_score": avg_score,
        "p50": percentile(latencies, 50) if latencies else None,
        "p95": percentile(latencies, 95) if latencies else None,
        "by_cat": dict(by_cat),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute pass rates, mean score, and p50/p95 latency from an LLM eval JSONL file."
    )
    parser.add_argument("results_file", type=Path, help="Path to candidate evaluation results (.jsonl)")
    parser.add_argument("--baseline", type=Path, default=None, help="Optional baseline results (.jsonl) for delta comparison")
    args = parser.parse_args()

    try:
        rows = load_rows(args.results_file)
        cand = summarize(rows) if rows else None
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not rows:
        print("Error: No evaluation rows found.", file=sys.stderr)
        return 1

    print(f"Total cases : {cand['total']}")
    print(f"Pass rate   : {cand['passed']}/{cand['total']} ({cand['pass_rate']:.1f}%)")
    print(f"Mean score  : {cand['avg_score']:.3f}")
    if cand["p50"] is not None:
        print(f"Latency p50 : {cand['p50']:.1f} ms")
        print(f"Latency p95 : {cand['p95']:.1f} ms")

    if args.baseline:
        try:
            base_rows = load_rows(args.baseline)
            if not base_rows:
                print(f"Error loading baseline: {args.baseline} contains no evaluation rows.", file=sys.stderr)
                return 1
            base = summarize(base_rows)
        except (OSError, ValueError) as exc:
            print(f"Error loading baseline: {exc}", file=sys.stderr)
            return 1
        print("\nDelta vs baseline:")
        print(f"  Pass rate : {cand['pass_rate'] - base['pass_rate']:+.1f} pp")
        print(f"  Mean score: {cand['avg_score'] - base['avg_score']:+.3f}")
        if cand["p95"] is not None and base["p95"] is not None:
            print(f"  Latency p95: {cand['p95'] - base['p95']:+.1f} ms")

    print("\nBy category:")
    for cat, stats in sorted(cand["by_cat"].items(), key=lambda item: str(item[0])):
        rate = (stats["passed"] / stats["total"]) * 100.0
        print(f"  - {cat}: {stats['passed']}/{stats['total']} ({rate:.1f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

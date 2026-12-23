"""Run the STYLA evaluation suite.

Usage (from the repository root):

    python scripts/run_eval.py                   # offline agents (fast, deterministic)
    python scripts/run_eval.py --llm             # real LLM agents from .env
    python scripts/run_eval.py --llm --judge     # also judge each case with the LLM
    python scripts/run_eval.py --out eval_report.md
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from styla.config import load_env
from styla.eval_harness import golden_cases, judge_case, run_suite
from styla.tools.llm import LLMClient


def to_markdown(report: dict) -> str:
    lines = [
        "# STYLA evaluation report",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Mode: {report['mode']}",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | --- |",
    ]
    lines += [f"| {key} | {value} |" for key, value in report["summary"].items()]
    lines += [
        "",
        "## Cases",
        "",
        "| Case | Complete | Accessorized | Formality gap | Season match | Confidence | Pass |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for result in report["results"]:
        m = result["metrics"]
        lines.append(
            f"| {result['case']} | {m['complete']} | {m['accessorized']} | "
            f"{m['formality_gap']} | {m['season_match']} | {m['confidence']} | "
            f"{'yes' if m['pass'] else 'no'} |"
        )
    if report.get("judge"):
        lines += ["", "## LLM judge", "", f"Average judge score: **{report['judge']['average']}**", ""]
        for case, judged in report["judge"]["cases"].items():
            lines.append(f"- **{case}**: {judged.get('overall')} - {judged.get('verdict', '')}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the STYLA evaluation suite.")
    parser.add_argument("--llm", action="store_true", help="use real LLM agents from .env")
    parser.add_argument("--judge", action="store_true", help="also judge each case with the LLM")
    parser.add_argument("--out", type=Path, help="write a markdown report to this path")
    args = parser.parse_args()

    load_env()
    llm = LLMClient.from_env() if (args.llm or args.judge) else None
    if args.judge and not llm:
        raise SystemExit("--judge needs at least one LLM provider key in .env")

    cases = golden_cases()
    suite = run_suite(cases, llm=llm if args.llm else None)

    report: dict = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "llm" if args.llm else "offline",
        "summary": suite["summary"],
        "results": [
            {"case": result.case, "metrics": result.metrics, "looks": result.looks}
            for result in suite["results"]
        ],
    }

    if args.judge and llm:
        judged = {
            result.case: judge_case(llm, case, result)
            for case, result in zip(cases, suite["results"])
        }
        scores = [float(entry.get("overall", 0)) for entry in judged.values()]
        report["judge"] = {
            "average": round(statistics.mean(scores), 2) if scores else 0,
            "cases": judged,
        }

    print(json.dumps(report["summary"], indent=2))
    if report.get("judge"):
        print(f"LLM judge average: {report['judge']['average']}")

    if args.out:
        args.out.write_text(to_markdown(report), encoding="utf-8")
        args.out.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"report written to {args.out} (+ .json)")


if __name__ == "__main__":
    main()

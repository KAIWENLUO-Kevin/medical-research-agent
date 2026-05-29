from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from app.orchestrator import run_research_bundle
from app.report import bundle_to_report, save_report_artifacts


@dataclass
class EvaluationCase:
    case_id: str
    query: str
    expected_intent: str
    expected_sections: list[str]
    max_results: int = 2


def load_cases(path: Path) -> list[EvaluationCase]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases: list[EvaluationCase] = []
    for item in payload:
        cases.append(
            EvaluationCase(
                case_id=item["case_id"],
                query=item["query"],
                expected_intent=item["expected_intent"],
                expected_sections=item["expected_sections"],
                max_results=int(item.get("max_results", 2)),
            )
        )
    return cases


def score_case(case: EvaluationCase) -> dict:
    bundle = run_research_bundle(case.query, max_results=case.max_results)
    report = bundle_to_report(bundle)
    actual_sections = {section.source for section in report.sections}

    intent_ok = bundle.intent == case.expected_intent
    section_hits = [section for section in case.expected_sections if section in actual_sections]
    section_score = len(section_hits) / max(len(case.expected_sections), 1)
    warning_penalty = 0.05 if bundle.warnings else 0.0
    item_count = report.total_items
    item_score = min(item_count / max(case.max_results, 1), 1.0)
    citation_score = report.citation_coverage

    score = max(
        0.0,
        round(
            (0.30 if intent_ok else 0.0)
            + 0.30 * section_score
            + 0.20 * item_score
            + 0.20 * citation_score
            - warning_penalty,
            3,
        ),
    )

    return {
        "case_id": case.case_id,
        "query": case.query,
        "expected_intent": case.expected_intent,
        "actual_intent": bundle.intent,
        "expected_sections": case.expected_sections,
        "actual_sections": sorted(actual_sections),
        "warnings": bundle.warnings,
        "items_returned": item_count,
        "citation_coverage": report.citation_coverage,
        "warning_rate": report.warning_rate,
        "score": score,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the healthcare agent evaluation set.")
    parser.add_argument(
        "--cases",
        type=Path,
        default=Path("eval/cases.json"),
        help="Path to the evaluation cases JSON file",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to write a JSON evaluation report",
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=None,
        help="Optional directory to save per-run report artifacts for the last case",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cases = load_cases(args.cases)
    results = [score_case(case) for case in cases]
    average = round(sum(item["score"] for item in results) / max(len(results), 1), 3)

    print(f"Cases: {len(results)}")
    print(f"Average score: {average}")
    for result in results:
        print(
            f"- {result['case_id']}: {result['score']} | "
            f"intent={result['actual_intent']} | sections={','.join(result['actual_sections'])}"
        )

    report = {
        "average_score": average,
        "results": results,
    }
    if args.output:
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.artifacts and cases:
        last_bundle = run_research_bundle(cases[-1].query, max_results=cases[-1].max_results)
        last_report = bundle_to_report(last_bundle)
        save_report_artifacts(last_report, args.artifacts)


if __name__ == "__main__":
    main()

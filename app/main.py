from __future__ import annotations

import argparse

from app.orchestrator import run_research_bundle
from app.report import bundle_to_report, render_text_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the medical research agent across PubMed, ClinicalTrials.gov, and openFDA."
    )
    parser.add_argument("query", type=str, help="Disease, drug, or research question")
    parser.add_argument(
        "--max-results",
        type=int,
        default=5,
        help="Maximum number of PubMed articles to retrieve",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bundle = run_research_bundle(query=args.query, max_results=args.max_results)
    report = bundle_to_report(bundle)
    summary = render_text_report(report)
    print(summary)


if __name__ == "__main__":
    main()

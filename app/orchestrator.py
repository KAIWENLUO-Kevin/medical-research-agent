from __future__ import annotations

from app.query_utils import extract_drug_candidate
from app.routing import classify_intent
from app.schemas import ResearchBundle
from app.trace import AgentTrace
from tools.clinical_trials import search_trials
from tools.openfda import search_fda_events
from tools.pubmed import search_pubmed


def run_research_bundle(query: str, max_results: int = 5, trace: AgentTrace | None = None) -> ResearchBundle:
    intent = classify_intent(query)
    if trace is not None:
        trace.add("route", f"intent={intent}")

    warnings: list[str] = []
    pubmed_result = None
    trial_result = None
    fda_result = None

    try:
        pubmed_result = search_pubmed(query=query, max_results=max_results)
        if trace is not None:
            trace.add("pubmed", f"retrieved={len(pubmed_result.articles)}")
    except Exception as exc:  # noqa: BLE001 - keep the agent resilient to source failures
        warnings.append(f"PubMed lookup failed: {exc}")
        if trace is not None:
            trace.add("pubmed_error", str(exc))

    if intent in {"trial", "mixed"}:
        try:
            trial_result = search_trials(query=query, max_results=max_results)
            if trace is not None:
                trace.add("clinical_trials", f"retrieved={len(trial_result.trials)}")
        except Exception as exc:  # noqa: BLE001
            warnings.append(f"ClinicalTrials.gov lookup failed: {exc}")
            if trace is not None:
                trace.add("clinical_trials_error", str(exc))

    if intent in {"safety", "mixed"}:
        drug_name = extract_drug_candidate(query)
        if not drug_name:
            warnings.append(
                "openFDA skipped: no clear drug name detected in the query. "
                "For safety signals, specify a medication name."
            )
            if trace is not None:
                trace.add("openfda_skip", "no clear drug name detected")
        else:
            try:
                fda_result = search_fda_events(query=query, drug_name=drug_name, max_results=max_results)
                if trace is not None:
                    trace.add("openfda", f"retrieved={len(fda_result.events)} for drug={drug_name}")
            except Exception as exc:  # noqa: BLE001
                warnings.append(f"openFDA lookup failed: {exc}")
                if trace is not None:
                    trace.add("openfda_error", str(exc))

    return ResearchBundle(
        query=query,
        intent=intent,
        pubmed=pubmed_result,
        trials=trial_result,
        safety_events=fda_result,
        warnings=warnings,
    )

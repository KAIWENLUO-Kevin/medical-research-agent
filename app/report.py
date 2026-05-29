from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import json
import re
from datetime import datetime

from app.schemas import ResearchBundle


@dataclass
class EvidenceItem:
    label: str
    title: str
    subtitle: str = ""
    details: list[str] = field(default_factory=list)
    url: str = ""
    score: float = 0.0
    rationale: str = ""


@dataclass
class EvidenceSection:
    source: str
    title: str
    summary: str = ""
    note: str = ""
    items: list[EvidenceItem] = field(default_factory=list)
    total_results: int = 0
    top_score: float = 0.0


@dataclass
class SourceComparisonRow:
    source: str
    title: str
    returned: int
    available: int
    coverage: float
    top_score: float
    note: str = ""


@dataclass
class UnifiedReport:
    query: str
    intent: str
    warnings: list[str] = field(default_factory=list)
    sections: list[EvidenceSection] = field(default_factory=list)
    comparison_rows: list[SourceComparisonRow] = field(default_factory=list)
    source_coverage: dict[str, int] = field(default_factory=dict)
    total_items: int = 0
    citation_coverage: float = 0.0
    warning_rate: float = 0.0


def _truncate(text: str, limit: int) -> str:
    cleaned = " ".join(text.split()).strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def _format_list(values: list[str], limit: int = 3) -> str:
    if not values:
        return "N/A"
    clipped = values[:limit]
    text = ", ".join(clipped)
    if len(values) > limit:
        text += ", et al."
    return text


def _query_terms(query: str) -> list[str]:
    stopwords = {
        "the",
        "and",
        "for",
        "with",
        "of",
        "in",
        "to",
        "a",
        "an",
        "on",
        "or",
        "by",
        "is",
        "are",
        "what",
        "latest",
        "safety",
        "trial",
        "trials",
        "clinical",
        "study",
        "studies",
        "paper",
        "papers",
        "evidence",
        "data",
        "review",
    }
    terms = []
    for token in re.findall(r"[A-Za-z0-9-]+", query.lower()):
        cleaned = token.strip("-")
        if len(cleaned) < 3 or cleaned in stopwords:
            continue
        terms.append(cleaned)
    return terms


def _match_score(text: str, terms: list[str]) -> float:
    if not text or not terms:
        return 0.0
    lowered = text.lower()
    return float(sum(1 for term in terms if term in lowered))


def _score_pubmed_article(title: str, abstract: str, year: str, terms: list[str]) -> tuple[float, str]:
    title_score = _match_score(title, terms) * 2.0
    abstract_score = _match_score(abstract, terms) * 1.0
    recency_bonus = 0.0
    if year.isdigit():
        year_value = int(year)
        current_year = datetime.now().year
        age = max(current_year - year_value, 0)
        if age <= 2:
            recency_bonus = 1.0
        elif age <= 5:
            recency_bonus = 0.5
    score = round(title_score + abstract_score + recency_bonus, 3)
    if score == 0:
        rationale = "Low textual overlap with the query"
    else:
        rationale = "Matched query terms in title/abstract"
        if recency_bonus:
            rationale += " and recent publication date"
    return score, rationale


def _score_trial_record(title: str, conditions: list[str], phases: list[str], interventions: list[str], summary: str, status: str, terms: list[str]) -> tuple[float, str]:
    title_score = _match_score(title, terms) * 2.0
    condition_score = _match_score(" ".join(conditions), terms) * 1.5
    intervention_score = _match_score(" ".join(interventions), terms) * 1.5
    summary_score = _match_score(summary, terms) * 0.75
    status_bonus = 0.0
    lowered_status = status.lower()
    if any(keyword in lowered_status for keyword in ("recruit", "active", "enrolling")):
        status_bonus = 0.75
    phase_bonus = 0.25 if phases else 0.0
    score = round(title_score + condition_score + intervention_score + summary_score + status_bonus + phase_bonus, 3)
    if score == 0:
        rationale = "Low overlap with query terms"
    else:
        rationale = "Matched query terms across title, conditions, or interventions"
    return score, rationale


def _score_fda_event(drug_name: str, reactions: list[str], terms: list[str]) -> tuple[float, str]:
    drug_score = _match_score(drug_name, terms) * 2.5
    reaction_score = _match_score(" ".join(reactions), terms) * 0.75
    score = round(drug_score + reaction_score, 3)
    if score == 0:
        rationale = "Safety signal is weakly matched to the query"
    else:
        rationale = "Matched the drug name and reported reactions"
    return score, rationale


def bundle_to_report(bundle: ResearchBundle) -> UnifiedReport:
    sections: list[EvidenceSection] = []
    comparison_rows: list[SourceComparisonRow] = []
    terms = _query_terms(bundle.query)
    source_coverage = {
        "pubmed": len(bundle.pubmed.articles) if bundle.pubmed else 0,
        "clinical_trials": len(bundle.trials.trials) if bundle.trials else 0,
        "openfda": len(bundle.safety_events.events) if bundle.safety_events else 0,
    }

    if bundle.pubmed:
        items: list[EvidenceItem] = []
        seen_titles: set[str] = set()
        for idx, article in enumerate(bundle.pubmed.articles, start=1):
            normalized_title = " ".join(article.title.lower().split())
            if normalized_title in seen_titles:
                continue
            seen_titles.add(normalized_title)
            score, rationale = _score_pubmed_article(
                title=article.title,
                abstract=article.abstract,
                year=article.publication_year,
                terms=terms,
            )
            authors = _format_list(article.authors, limit=3)
            abstract = _truncate(article.abstract.replace("\n", " "), 220)
            details = [
                f"Authors: {authors}",
                f"Journal: {article.journal or 'N/A'}",
                f"Year: {article.publication_year or 'N/A'}",
                f"Match score: {score}",
            ]
            if abstract:
                details.append(f"Abstract: {abstract}")
            items.append(
                EvidenceItem(
                    label=f"P{idx}",
                    title=article.title,
                    subtitle=article.url,
                    details=details,
                    url=article.url,
                    score=score,
                    rationale=rationale,
                )
            )

        items.sort(key=lambda item: (-item.score, item.title.lower()))
        for idx, item in enumerate(items, start=1):
            item.label = f"P{idx}"

        sections.append(
            EvidenceSection(
                source="pubmed",
                title="PubMed Literature",
                summary=f"Retrieved {len(items)} article(s) from PubMed.",
                items=items,
                total_results=bundle.pubmed.total_results,
                top_score=items[0].score if items else 0.0,
            )
        )
        coverage = round(len(items) / max(bundle.pubmed.total_results, 1), 3)
        comparison_rows.append(
            SourceComparisonRow(
                source="pubmed",
                title="PubMed",
                returned=len(items),
                available=bundle.pubmed.total_results,
                coverage=coverage,
                top_score=items[0].score if items else 0.0,
                note="Best for peer-reviewed literature",
            )
        )

    if bundle.trials:
        items = []
        seen_ids: set[str] = set()
        for idx, trial in enumerate(bundle.trials.trials, start=1):
            if trial.nct_id in seen_ids:
                continue
            seen_ids.add(trial.nct_id)
            score, rationale = _score_trial_record(
                title=trial.title,
                conditions=trial.conditions,
                phases=trial.phases,
                interventions=trial.interventions,
                summary=trial.brief_summary,
                status=trial.status,
                terms=terms,
            )
            details = [
                f"Status: {trial.status or 'N/A'}",
                f"Conditions: {_format_list(trial.conditions)}",
                f"Phases: {_format_list(trial.phases)}",
                f"Match score: {score}",
            ]
            if trial.interventions:
                details.append(f"Interventions: {_format_list(trial.interventions, limit=5)}")
            if trial.brief_summary:
                details.append(f"Summary: {_truncate(trial.brief_summary, 220)}")
            items.append(
                EvidenceItem(
                    label=f"T{idx}",
                    title=trial.title,
                    subtitle=trial.url,
                    details=details,
                    url=trial.url,
                    score=score,
                    rationale=rationale,
                )
            )

        items.sort(key=lambda item: (-item.score, item.title.lower()))
        for idx, item in enumerate(items, start=1):
            item.label = f"T{idx}"

        sections.append(
            EvidenceSection(
                source="clinical_trials",
                title="ClinicalTrials.gov Trials",
                summary=f"Retrieved {len(items)} trial(s) from ClinicalTrials.gov.",
                items=items,
                total_results=bundle.trials.total_results,
                top_score=items[0].score if items else 0.0,
            )
        )
        coverage = round(len(items) / max(bundle.trials.total_results, 1), 3)
        comparison_rows.append(
            SourceComparisonRow(
                source="clinical_trials",
                title="ClinicalTrials.gov",
                returned=len(items),
                available=bundle.trials.total_results,
                coverage=coverage,
                top_score=items[0].score if items else 0.0,
                note="Best for ongoing or historical study design signals",
            )
        )

    if bundle.safety_events:
        items = []
        seen_reports: set[str] = set()
        for idx, event in enumerate(bundle.safety_events.events, start=1):
            if event.safety_report_id in seen_reports:
                continue
            seen_reports.add(event.safety_report_id)
            score, rationale = _score_fda_event(event.drug_name, event.reaction_terms, terms)
            details = [
                f"Drug: {event.drug_name or 'N/A'}",
                f"Country: {event.country or 'N/A'}",
                f"Patient age: {event.patient_age or 'N/A'}",
                f"Patient sex: {event.patient_sex or 'N/A'}",
                f"Match score: {score}",
            ]
            if event.reaction_terms:
                details.append(f"Reactions: {_format_list(event.reaction_terms, limit=5)}")
            items.append(
                EvidenceItem(
                    label=f"F{idx}",
                    title=f"Safety report {event.safety_report_id}",
                    subtitle="openFDA drug event report",
                    details=details,
                    url="https://open.fda.gov/",
                    score=score,
                    rationale=rationale,
                )
            )

        items.sort(key=lambda item: (-item.score, item.title.lower()))
        for idx, item in enumerate(items, start=1):
            item.label = f"F{idx}"

        sections.append(
            EvidenceSection(
                source="openfda",
                title="openFDA Safety Signals",
                summary=f"Retrieved {len(items)} report(s) from openFDA out of {bundle.safety_events.total_results} available.",
                note="openFDA adverse event reports are signals only and do not prove causation.",
                items=items,
                total_results=bundle.safety_events.total_results,
                top_score=items[0].score if items else 0.0,
            )
        )
        coverage = round(len(items) / max(bundle.safety_events.total_results, 1), 3)
        comparison_rows.append(
            SourceComparisonRow(
                source="openfda",
                title="openFDA",
                returned=len(items),
                available=bundle.safety_events.total_results,
                coverage=coverage,
                top_score=items[0].score if items else 0.0,
                note="Best for public adverse event signal review",
            )
        )

    total_items = sum(len(section.items) for section in sections)
    citation_items = 0
    for section in sections:
        for item in section.items:
            if item.subtitle or item.url:
                citation_items += 1
    citation_coverage = round(citation_items / max(total_items, 1), 3)
    warning_rate = round(len(bundle.warnings) / max(len(sections), 1), 3)

    return UnifiedReport(
        query=bundle.query,
        intent=bundle.intent,
        warnings=bundle.warnings,
        sections=sections,
        comparison_rows=sorted(comparison_rows, key=lambda row: (-row.top_score, row.title.lower())),
        source_coverage=source_coverage,
        total_items=total_items,
        citation_coverage=citation_coverage,
        warning_rate=warning_rate,
    )


def render_text_report(report: UnifiedReport) -> str:
    lines: list[str] = []
    lines.append(f'Query: "{report.query}"')
    lines.append(f"Intent: {report.intent}")
    lines.append(
        f"Metrics: sections={len(report.sections)}, items={report.total_items}, "
        f"citation_coverage={report.citation_coverage}, warning_rate={report.warning_rate}"
    )
    if report.comparison_rows:
        lines.append("")
        lines.append("Source comparison:")
        for row in report.comparison_rows:
            lines.append(
                f"- {row.title}: returned={row.returned}/{row.available}, "
                f"coverage={row.coverage}, top_score={row.top_score}"
            )

    if report.warnings:
        lines.append("")
        lines.append("Warnings:")
        for warning in report.warnings:
            lines.append(f"- {warning}")

    for section in report.sections:
        lines.append("")
        lines.append(section.title)
        lines.append(section.summary)
        if section.note:
            lines.append(section.note)
        for item in section.items:
            lines.append(f"[{item.label}] {item.title} (score={item.score})")
            if item.subtitle:
                lines.append(f"    Source: {item.subtitle}")
            for detail in item.details:
                lines.append(f"    {detail}")
    return "\n".join(lines)


def render_markdown_report(report: UnifiedReport) -> str:
    lines: list[str] = []
    lines.append(f'# "{report.query}"')
    lines.append(f"**Intent:** {report.intent}")
    lines.append(
        f"**Metrics:** sections={len(report.sections)}, items={report.total_items}, "
        f"citation_coverage={report.citation_coverage}, warning_rate={report.warning_rate}"
    )
    if report.comparison_rows:
        lines.append("## Source Comparison")
        lines.append("| Source | Returned | Available | Coverage | Top score | Note |")
        lines.append("| --- | ---: | ---: | ---: | ---: | --- |")
        for row in report.comparison_rows:
            lines.append(
                f"| {row.title} | {row.returned} | {row.available} | {row.coverage:.0%} | "
                f"{row.top_score} | {row.note} |"
            )
    if report.warnings:
        lines.append("## Warnings")
        for warning in report.warnings:
            lines.append(f"- {warning}")

    for section in report.sections:
        lines.append(f"## {section.title}")
        lines.append(section.summary)
        if section.note:
            lines.append(f"> {section.note}")
        for item in section.items:
            lines.append(f"### {item.label}. {item.title} (score={item.score})")
            if item.subtitle:
                lines.append(f"**Link:** {item.subtitle}")
            for detail in item.details:
                lines.append(f"- {detail}")
    return "\n".join(lines)


def report_to_json(report: UnifiedReport) -> dict:
    return {
        "query": report.query,
        "intent": report.intent,
        "warnings": report.warnings,
        "metrics": {
            "total_sections": len(report.sections),
            "total_items": report.total_items,
            "citation_coverage": report.citation_coverage,
            "warning_rate": report.warning_rate,
            "source_coverage": report.source_coverage,
        },
        "comparison_rows": [
            {
                "source": row.source,
                "title": row.title,
                "returned": row.returned,
                "available": row.available,
                "coverage": row.coverage,
                "top_score": row.top_score,
                "note": row.note,
            }
            for row in report.comparison_rows
        ],
        "sections": [
            {
                "source": section.source,
                "title": section.title,
                "summary": section.summary,
                "note": section.note,
                "total_results": section.total_results,
                "top_score": section.top_score,
                "items": [
                    {
                        "label": item.label,
                        "title": item.title,
                        "subtitle": item.subtitle,
                        "details": item.details,
                        "url": item.url,
                        "score": item.score,
                        "rationale": item.rationale,
                    }
                    for item in section.items
                ],
            }
            for section in report.sections
        ],
    }


def save_report_artifacts(report: UnifiedReport, output_dir: str | Path) -> dict[str, Path]:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "report.json"
    md_path = out_dir / "report.md"
    txt_path = out_dir / "report.txt"

    json_path.write_text(json.dumps(report_to_json(report), ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown_report(report), encoding="utf-8")
    txt_path.write_text(render_text_report(report), encoding="utf-8")

    return {
        "json": json_path,
        "markdown": md_path,
        "text": txt_path,
    }

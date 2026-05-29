from __future__ import annotations

from app.report import EvidenceItem, EvidenceSection, UnifiedReport, render_text_report
from app.schemas import SearchResult


def build_grounded_summary(search_result: SearchResult) -> str:
    section = EvidenceSection(
        source="pubmed",
        title="PubMed Literature",
        summary=f"Retrieved {len(search_result.articles)} article(s) from PubMed.",
        items=[],
    )
    if not search_result.articles:
        report = UnifiedReport(
            query=search_result.query,
            intent="literature",
            sections=[section],
        )
        return render_text_report(report)

    for idx, article in enumerate(search_result.articles, start=1):
        author_text = ", ".join(article.authors[:3]) if article.authors else "Authors unavailable"
        if len(article.authors) > 3:
            author_text += ", et al."
        abstract_snippet = article.abstract.replace("\n", " ").strip()
        if len(abstract_snippet) > 260:
            abstract_snippet = abstract_snippet[:257].rstrip() + "..."
        details = [
            f"Authors: {author_text}",
            f"Journal: {article.journal or 'journal unavailable'}",
            f"Year: {article.publication_year or 'year unavailable'}",
        ]
        if abstract_snippet:
            details.append(f"Abstract: {abstract_snippet}")
        section.items.append(
            EvidenceItem(
                label=f"P{idx}",
                title=article.title,
                subtitle=article.url,
                details=details,
                url=article.url,
            )
        )

    report = UnifiedReport(query=search_result.query, intent="literature", sections=[section])
    return render_text_report(report)

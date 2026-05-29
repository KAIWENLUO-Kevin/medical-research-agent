from __future__ import annotations

from app.report import bundle_to_report, render_text_report
from app.schemas import ResearchBundle


def summarize_bundle(bundle: ResearchBundle) -> str:
    return render_text_report(bundle_to_report(bundle))

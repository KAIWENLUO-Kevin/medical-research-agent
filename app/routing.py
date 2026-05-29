from __future__ import annotations


def classify_intent(query: str) -> str:
    text = query.lower()

    trial_keywords = [
        "trial",
        "clinical",
        "recruiting",
        "phase",
    ]
    safety_keywords = [
        "safety",
        "adverse",
        "side effect",
        "warning",
        "pharmacovigilance",
        "fda",
    ]
    literature_keywords = [
        "paper",
        "review",
        "study",
        "article",
        "literature",
        "mechanism",
        "evidence",
    ]

    has_safety = any(keyword in text for keyword in safety_keywords)
    has_trial = any(keyword in text for keyword in trial_keywords)
    has_literature = any(keyword in text for keyword in literature_keywords)

    if has_safety and (has_trial or has_literature):
        return "mixed"
    if has_safety:
        return "safety"
    if has_trial and has_literature:
        return "mixed"
    if has_trial:
        return "trial"
    if has_literature:
        return "literature"
    return "literature"

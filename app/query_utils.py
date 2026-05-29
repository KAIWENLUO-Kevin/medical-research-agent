from __future__ import annotations

import re


NON_DRUG_TOKENS = {
    "safety",
    "adverse",
    "events",
    "event",
    "side",
    "effects",
    "effect",
    "warning",
    "warnings",
    "signal",
    "signals",
    "toxicity",
    "toxicities",
    "fda",
    "drug",
    "drugs",
    "report",
    "reports",
    "clinical",
    "trial",
    "trials",
    "study",
    "studies",
    "paper",
    "review",
    "literature",
    "evidence",
    "pubmed",
    "pubmeds",
    "cancer",
    "glioblastoma",
    "tumor",
    "tumour",
    "disease",
    "syndrome",
    "therapy",
    "treatment",
}

DRUG_SUFFIXES = (
    "mab",
    "nib",
    "vir",
    "xaban",
    "parin",
    "pril",
    "sartan",
    "olol",
    "statin",
    "oxetine",
    "prazole",
    "glitazone",
    "gliptin",
    "gliflozin",
    "tide",
    "glutide",
    "nide",
    "mide",
    "caine",
    "pam",
    "cycline",
    "mycin",
    "platin",
    "zumab",
    "tuzumab",
    "tinib",
    "inib",
    "cept",
    "floxacin",
)


def extract_drug_candidate(query: str) -> str | None:
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9-]*", query)
    candidates = [token for token in tokens if token.lower() not in NON_DRUG_TOKENS]
    if not candidates:
        return None

    for token in reversed(candidates):
        normalized = token.strip("-")
        if len(normalized) < 4:
            continue
        lower = normalized.lower()
        if any(lower.endswith(suffix) for suffix in DRUG_SUFFIXES):
            return normalized

    if len(candidates) == 1 and len(candidates[0]) >= 4:
        return candidates[0]

    return None


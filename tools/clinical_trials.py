from __future__ import annotations

import requests

from app.schemas import ClinicalTrialRecord, TrialSearchResult


BASE_URL = "https://clinicaltrials.gov/api/v2/studies"
STUDY_URL = "https://clinicaltrials.gov/study/{nct_id}"


def _as_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    return [str(value)] if str(value).strip() else []


def _extract_trials(studies: list[dict]):
    for study in studies:
        protocol = study.get("protocolSection", {})
        id_module = protocol.get("identificationModule", {})
        status_module = protocol.get("statusModule", {})
        sponsor_module = protocol.get("sponsorCollaboratorsModule", {})
        conditions_module = protocol.get("conditionsModule", {})
        design_module = protocol.get("designModule", {})
        arms_module = protocol.get("armsInterventionsModule", {})
        description_module = protocol.get("descriptionModule", {})

        nct_id = str(id_module.get("nctId", "")).strip()
        title = str(id_module.get("briefTitle", "")).strip()
        if not nct_id or not title:
            continue

        interventions = []
        for item in arms_module.get("interventions", []) or []:
            name = str(item.get("name", "")).strip()
            if name:
                interventions.append(name)

        sponsor = ""
        lead_sponsor = sponsor_module.get("leadSponsor") or {}
        if isinstance(lead_sponsor, dict):
            sponsor = str(lead_sponsor.get("name", "")).strip()

        yield ClinicalTrialRecord(
            nct_id=nct_id,
            title=title,
            status=str(status_module.get("overallStatus", "")).strip(),
            conditions=_as_list(conditions_module.get("conditions")),
            phases=_as_list(design_module.get("phases")),
            interventions=interventions,
            sponsor=sponsor,
            brief_summary=str(description_module.get("briefSummary", "")).strip(),
            url=STUDY_URL.format(nct_id=nct_id),
        )


def search_trials(query: str, max_results: int = 5) -> TrialSearchResult:
    response = requests.get(
        BASE_URL,
        params={
            "query.term": query,
            "pageSize": max_results,
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    studies = payload.get("studies", []) or []
    total_results = len(studies)

    trials = list(_extract_trials(studies))
    return TrialSearchResult(query=query, total_results=total_results, trials=trials)

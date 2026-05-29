from __future__ import annotations

import re

import requests

from app.schemas import FDAEventRecord, FDAEventSearchResult


BASE_URL = "https://api.fda.gov/drug/event.json"


def _safe_str(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _extract_reaction_terms(patient: dict) -> list[str]:
    reactions = []
    for item in patient.get("reaction", []) or []:
        term = _safe_str(item.get("reactionmeddrapt"))
        if term:
            reactions.append(term)
    return reactions


def _normalize_drug_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def _extract_drug_name(patient: dict, preferred_name: str | None = None) -> str:
    preferred_normalized = _normalize_drug_name(preferred_name or "")
    first_product = ""
    for drug in patient.get("drug", []) or []:
        product = _safe_str(drug.get("medicinalproduct"))
        active = _safe_str(drug.get("activesubstancename"))
        if product and not first_product:
            first_product = product
        if preferred_normalized:
            if product and _normalize_drug_name(product) == preferred_normalized:
                return product
            if active and _normalize_drug_name(active) == preferred_normalized:
                return active
    if first_product:
        return first_product
    return ""


def _build_search_query(drug_name: str) -> str:
    normalized = drug_name.strip()
    if not normalized:
        return ""
    return f'patient.drug.medicinalproduct:"{normalized}"'


def search_fda_events(query: str, max_results: int = 5, drug_name: str | None = None) -> FDAEventSearchResult:
    if not drug_name:
        return FDAEventSearchResult(query=query, total_results=0, events=[])

    search_query = _build_search_query(drug_name)
    response = requests.get(
        BASE_URL,
        params={
            "search": search_query,
            "limit": max_results,
        },
        timeout=30,
    )
    if response.status_code == 404:
        return FDAEventSearchResult(query=query, total_results=0, events=[])
    response.raise_for_status()
    payload = response.json()
    meta = payload.get("meta", {})
    total_results = int(_safe_str(meta.get("results", {}).get("total", 0)) or 0)

    events: list[FDAEventRecord] = []
    for item in payload.get("results", []) or []:
        patient = item.get("patient", {}) or {}
        events.append(
            FDAEventRecord(
                safety_report_id=_safe_str(item.get("safetyreportid")),
                drug_name=_extract_drug_name(patient, preferred_name=drug_name),
                reaction_terms=_extract_reaction_terms(patient),
                patient_age=_safe_str(patient.get("patientonsetage")),
                patient_sex=_safe_str(patient.get("patientsex")),
                country=_safe_str(item.get("primarysourcecountry")),
            )
        )

    return FDAEventSearchResult(query=query, total_results=total_results, events=events)

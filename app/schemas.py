from __future__ import annotations

from pydantic import BaseModel, Field


class ArticleRecord(BaseModel):
    pmid: str = Field(..., description="PubMed identifier")
    title: str = Field(..., description="Article title")
    journal: str = Field(default="", description="Journal title")
    publication_year: str = Field(default="", description="Publication year")
    authors: list[str] = Field(default_factory=list, description="Author list")
    abstract: str = Field(default="", description="Abstract text")
    url: str = Field(..., description="Canonical PubMed URL")


class SearchResult(BaseModel):
    query: str
    total_results: int
    articles: list[ArticleRecord] = Field(default_factory=list)


class ClinicalTrialRecord(BaseModel):
    nct_id: str = Field(..., description="ClinicalTrials.gov NCT identifier")
    title: str = Field(..., description="Brief title")
    status: str = Field(default="", description="Recruitment or study status")
    conditions: list[str] = Field(default_factory=list, description="Conditions studied")
    phases: list[str] = Field(default_factory=list, description="Study phases")
    interventions: list[str] = Field(default_factory=list, description="Intervention names")
    sponsor: str = Field(default="", description="Lead sponsor")
    brief_summary: str = Field(default="", description="Short study summary")
    url: str = Field(..., description="Canonical study URL")


class TrialSearchResult(BaseModel):
    query: str
    total_results: int
    trials: list[ClinicalTrialRecord] = Field(default_factory=list)


class FDAEventRecord(BaseModel):
    safety_report_id: str = Field(..., description="openFDA safety report identifier")
    drug_name: str = Field(default="", description="Reported drug name")
    reaction_terms: list[str] = Field(default_factory=list, description="Reported adverse reactions")
    patient_age: str = Field(default="", description="Patient age if reported")
    patient_sex: str = Field(default="", description="Patient sex if reported")
    country: str = Field(default="", description="Primary source country")


class FDAEventSearchResult(BaseModel):
    query: str
    total_results: int
    events: list[FDAEventRecord] = Field(default_factory=list)


class ResearchBundle(BaseModel):
    query: str
    intent: str
    pubmed: SearchResult | None = None
    trials: TrialSearchResult | None = None
    safety_events: FDAEventSearchResult | None = None
    warnings: list[str] = Field(default_factory=list)

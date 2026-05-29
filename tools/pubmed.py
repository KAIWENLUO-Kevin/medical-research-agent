from __future__ import annotations

from typing import Iterable
from xml.etree import ElementTree as ET

import time
import requests

from app.schemas import ArticleRecord, SearchResult


ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
NCBI_TOOL = "medical-research-agent"


def _request_with_retry(url: str, params: dict, timeout: int = 30, attempts: int = 4):
    last_error: Exception | None = None
    for attempt in range(attempts):
        response = requests.get(
            url,
            params={**params, "tool": NCBI_TOOL},
            timeout=timeout,
        )
        if response.status_code not in {429} and response.status_code < 500:
            response.raise_for_status()
            return response

        last_error = requests.HTTPError(
            f"{response.status_code} error for {response.url}",
            response=response,
        )
        sleep_seconds = min(2 ** attempt, 8)
        time.sleep(sleep_seconds)

    if last_error is not None:
        raise last_error
    raise RuntimeError("PubMed request failed without a response")


def _safe_text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return "".join(node.itertext()).strip()


def _build_pubmed_url(pmid: str) -> str:
    return f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"


def _extract_authors(article_node: ET.Element) -> list[str]:
    authors: list[str] = []
    for author in article_node.findall(".//AuthorList/Author"):
        collective = _safe_text(author.find("CollectiveName"))
        if collective:
            authors.append(collective)
            continue

        last_name = _safe_text(author.find("LastName"))
        fore_name = _safe_text(author.find("ForeName"))
        full_name = " ".join(part for part in [fore_name, last_name] if part).strip()
        if full_name:
            authors.append(full_name)
    return authors


def _extract_publication_year(article_node: ET.Element) -> str:
    for path in [
        ".//PubDate/Year",
        ".//ArticleDate/Year",
        ".//DateCompleted/Year",
        ".//DateRevised/Year",
    ]:
        year = _safe_text(article_node.find(path))
        if year:
            return year
    return ""


def _iter_articles(xml_text: str) -> Iterable[ArticleRecord]:
    root = ET.fromstring(xml_text)
    for article_node in root.findall(".//PubmedArticle"):
        pmid = _safe_text(article_node.find(".//PMID"))
        title = _safe_text(article_node.find(".//ArticleTitle"))
        journal = _safe_text(article_node.find(".//Journal/Title"))
        publication_year = _extract_publication_year(article_node)
        abstract_parts = article_node.findall(".//Abstract/AbstractText")
        abstract = "\n".join(_safe_text(part) for part in abstract_parts if _safe_text(part)).strip()
        authors = _extract_authors(article_node)

        if not pmid or not title:
            continue

        yield ArticleRecord(
            pmid=pmid,
            title=title,
            journal=journal,
            publication_year=publication_year,
            authors=authors,
            abstract=abstract,
            url=_build_pubmed_url(pmid),
        )


def search_pubmed(query: str, max_results: int = 5) -> SearchResult:
    search_response = _request_with_retry(
        ESEARCH_URL,
        params={
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json",
            "sort": "relevance",
        },
    )
    search_payload = search_response.json()

    id_list: list[str] = search_payload.get("esearchresult", {}).get("idlist", [])
    total_count = int(search_payload.get("esearchresult", {}).get("count", 0))

    if not id_list:
        return SearchResult(query=query, total_results=total_count, articles=[])

    fetch_response = _request_with_retry(
        EFETCH_URL,
        params={
            "db": "pubmed",
            "id": ",".join(id_list),
            "retmode": "xml",
        },
    )

    articles = list(_iter_articles(fetch_response.text))
    return SearchResult(query=query, total_results=total_count, articles=articles)

# Medical Research and Trial Agent

A healthcare-focused AI application that retrieves and organizes evidence from public biomedical sources for disease, drug, and treatment-related questions.

This project is built as a portfolio-quality applied AI system for:

- AI Agent Engineer
- AI Application Engineer
- AI Application Development Engineer
- AI Data Analyst
- Healthcare / Medical AI roles
- Health LLM and evidence retrieval roles

## Overview

Medical research questions are often answered through fragmented manual searches across multiple public databases. This project turns that workflow into a single evidence retrieval pipeline.

Given a user query such as:

- `glioblastoma clinical trial safety`
- `semaglutide safety signals`
- `pembrolizumab trial evidence`

the system:

1. classifies the query intent
2. routes retrieval across the right sources
3. collects literature, trial, and safety evidence
4. normalizes heterogeneous results into a unified report
5. exports grounded outputs with source links and lightweight evaluation metrics

## What The System Does

### Inputs

- disease name
- drug name
- treatment or research question

### Connected data sources

- PubMed
- ClinicalTrials.gov
- openFDA

### Output

A structured evidence report containing:

- PubMed literature findings
- ClinicalTrials.gov trial results
- openFDA public adverse event signals
- source-level comparison
- evidence ranking
- citation-linked report export

## Why This Project Is Valuable

This is not a generic medical chatbot.

It is a grounded, multi-source healthcare research assistant that demonstrates:

- multi-tool retrieval orchestration
- healthcare data source integration
- structured evidence normalization
- source comparison and ranking
- report generation and export
- lightweight evaluation and traceability
- product-oriented AI application design

## Current Capabilities

- PubMed literature search and metadata parsing
- ClinicalTrials.gov trial retrieval
- openFDA safety event retrieval
- intent routing for `literature`, `trial`, `safety`, and `mixed` queries
- drug-name extraction for safety workflows
- unified report generation across heterogeneous sources
- deduplicated evidence sections
- heuristic evidence scoring and source comparison
- lightweight trace logging for recent runs
- repeatable evaluation cases and scoring
- Streamlit demo for interactive use
- JSON / Markdown / text export

## System Design

### Retrieval flow

1. user submits a medical query
2. routing logic classifies the query intent
3. orchestrator calls the relevant external tools
4. raw outputs are normalized into shared report structures
5. evidence items are scored, deduplicated, and grouped by source
6. the system renders a unified report for CLI, artifacts, or Streamlit

### Main components

- [app/routing.py](app/routing.py): intent classification
- [app/query_utils.py](app/query_utils.py): drug candidate extraction
- [app/orchestrator.py](app/orchestrator.py): multi-source workflow orchestration
- [tools/pubmed.py](tools/pubmed.py): PubMed retrieval
- [tools/clinical_trials.py](tools/clinical_trials.py): ClinicalTrials.gov retrieval
- [tools/openfda.py](tools/openfda.py): openFDA retrieval
- [app/report.py](app/report.py): normalization, scoring, comparison, export
- [app/evaluate.py](app/evaluate.py): evaluation runner
- [streamlit_app.py](streamlit_app.py): interactive demo

## Evaluation

The project includes a lightweight evaluation set in [eval/cases.json](eval/cases.json).

Current evaluation checks:

- intent classification correctness
- expected source section coverage
- item return sufficiency
- citation coverage
- warning behavior

Sample evaluation command:

```bash
python -m app.evaluate --cases eval/cases.json
```

Export report artifacts:

```bash
python -m app.evaluate --cases eval/cases.json --artifacts eval/artifacts
```

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the CLI:

```bash
python -m app.main "glioblastoma clinical trial safety" --max-results 5
```

Run the demo:

```bash
streamlit run streamlit_app.py
```

## Example Use Cases

- review recent literature for a disease mechanism or treatment topic
- identify active or historical clinical trials for a drug or condition
- inspect public adverse event signals for a medication
- compare what different healthcare data sources contribute to the same query

## Current Maturity

This project is strong as an interview portfolio project and applied AI system prototype.

It is not yet a production-grade healthcare AI platform.

Current limitations:

- no LLM-based final synthesis yet
- routing is heuristic rather than learned
- ranking is heuristic rather than reranker-based
- observability is lightweight rather than platform-level
- no production deployment, cache, or rate-limit management layer

## Planned Next Steps

- add LLM-based grounded synthesis on top of retrieved evidence
- improve routing and ranking strategies
- expand the evaluation set
- add stronger observability and tracing
- package the system for cleaner deployment and demo sharing

## Resume Positioning

This project is best positioned as evidence for:

- healthcare AI application engineering
- AI agent workflow design
- medical evidence retrieval and aggregation
- applied AI product thinking
- AI data analysis in healthcare-related contexts


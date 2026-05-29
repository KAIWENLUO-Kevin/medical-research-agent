# Medical Research and Trial Agent

An AI portfolio project designed to support internship applications for:

- AI Application Engineer
- AI Agent Engineer
- AI Data Analyst
- AI Product Manager / AI Product Operations
- AI Application Development Engineer
- AI Algorithm / Machine Learning / Deep Learning roles
- Healthcare / Medical AI Agent and Health LLM roles

## Project Goal

Build a healthcare-focused multi-source research agent that helps users answer questions such as:

- What are the latest studies related to a disease or drug?
- What clinical trials are currently active?
- Are there notable safety signals or adverse events from public regulatory data?
- How can these sources be summarized into a grounded, structured answer?

The system will retrieve and organize evidence from:

- PubMed
- ClinicalTrials.gov
- openFDA

## Why This Project Matters

This project is intentionally designed to prove:

- agent workflow design
- tool calling and retrieval orchestration
- healthcare data source integration
- evidence-grounded summarization
- evaluation and quality monitoring
- product thinking for applied AI systems

## MVP Scope

The first milestone is intentionally narrow:

1. Accept a disease / drug / research question input
2. Search PubMed
3. Return the top relevant papers
4. Produce a structured summary with citations
5. Expose the flow through a minimal CLI

## Current Features

- PubMed literature search
- ClinicalTrials.gov trial search
- openFDA safety signal search
- intent routing for literature / trial / safety / mixed queries
- unified structured report output
- lightweight agent trace logging
- deduped / normalized evidence sections
- source comparison view with sortable evidence ranking
- grounded, source-linked terminal summaries
- evaluation set for repeatable quality checks
- Streamlit demo for interactive use
- JSON / Markdown / text report export
- recent run history in the demo

## Run the Agent

From the project root:

```bash
python -m app.main "glioblastoma clinical trial safety" --max-results 5
```

Run evaluation:

```bash
python -m app.evaluate --cases eval/cases.json
```

Export evaluation artifacts:

```bash
python -m app.evaluate --cases eval/cases.json --artifacts eval/artifacts
```

Run the demo:

```bash
streamlit run streamlit_app.py
```

Example queries:

- `glioblastoma clinical trial safety`
- `semaglutide safety signals`
- `pembrolizumab trial evidence`

## Planned Milestones

### Milestone 1: PubMed Research Assistant

- PubMed query module
- article metadata extraction
- citation-grounded summary
- CLI demo

### Milestone 2: Multi-Source Agent

- add ClinicalTrials.gov
- add openFDA
- route questions to the right tools
- unify the output schema
- normalize evidence, deduplicate repeated items, and add traceability

### Milestone 3: Evaluation and Observability

- create an evaluation set
- define retrieval and answer quality metrics
- add tracing / logs
- compare prompting or routing strategies
- add source-level ranking and comparison views

### Milestone 4: Demo and Portfolio Packaging

- Streamlit web app
- architecture diagram
- screenshots and usage examples
- resume-ready project bullets

## Suggested Resume Positioning

This project is intended to become the main portfolio evidence for:

- AI agent and AI application roles
- healthcare / medical LLM roles
- AI data analysis roles
- technically strong AI product roles

## Development Principles

- Start simple and ship an end-to-end path first
- Prefer grounded outputs over impressive but unverifiable answers
- Keep every major feature demonstrable
- Build for resume value, GitHub credibility, and interview discussion quality

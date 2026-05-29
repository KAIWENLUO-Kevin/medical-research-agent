# Project Plan

## Project Name

Medical Research and Trial Agent

## Core User

Primary user:

- student researcher
- junior healthcare AI analyst
- research assistant

Secondary user:

- healthcare product analyst
- medical strategy intern
- AI application engineer working on evidence retrieval

## Core Problem

Healthcare questions are often answered with either:

- generic chatbot responses without reliable citations
- manual searching across multiple public websites

This project solves that by building a multi-tool agent that can retrieve evidence from trusted public sources and synthesize it into a structured answer.

## Target Query Types

Phase 1:

- disease-based query
- drug-based query
- treatment / research topic query

Examples:

- latest studies on glioblastoma immunotherapy
- recent clinical trials related to semaglutide
- safety signals for pembrolizumab

## MVP Deliverables

1. A working command-line app
2. PubMed retrieval with metadata parsing
3. Structured output:
   - title
   - year
   - authors
   - journal
   - abstract snippet
   - source URL
4. A generated summary with explicit citation references

## Success Criteria for Milestone 1

- user can enter a query
- the system returns relevant PubMed results
- output is structured and readable
- summary is grounded in retrieved items
- code is modular enough to extend later

## Technical Approach

Phase 1 stack:

- Python
- requests
- xml / json parsing
- simple local orchestration layer

Phase 2 candidate stack:

- OpenAI Agents SDK or LangGraph
- Streamlit
- pydantic
- evaluation tooling

Current implemented upgrades:

- unified report layer across all sources
- evidence deduplication and normalization
- lightweight trace logging per run
- cached Streamlit UI with recent-run history
- exportable JSON / Markdown / text artifacts

## What Makes This Resume-Worthy

By the end of the project, it should demonstrate:

- applied agent engineering
- healthcare data integration
- retrieval and evidence synthesis
- quality evaluation
- practical product thinking

## Immediate Next Step

Add stronger ranking and citation-grounding logic, then improve the demo with query history filters and a more explicit source comparison view.

## Current Run Command

```bash
python -m app.main "glioblastoma immunotherapy" --max-results 5
```

## Demo Command

```bash
streamlit run streamlit_app.py
```

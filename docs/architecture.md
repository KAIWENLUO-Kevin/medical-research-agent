# Architecture Overview

## Milestone 1

Current flow:

1. user submits query
2. app calls PubMed search
3. app fetches article metadata
4. parser extracts structured fields
5. summarizer formats grounded evidence output

## Planned Full Agent Flow

1. user submits query
2. routing layer classifies intent:
   - literature
   - trial
   - safety
   - mixed
3. selected tools are called
4. outputs are normalized into a common schema
5. evidence is aggregated and summarized
6. answer is returned with citations and source grouping

## Design Principles

- every answer should be source-grounded
- every tool output should be structured
- every expansion step should remain demonstrable in interviews


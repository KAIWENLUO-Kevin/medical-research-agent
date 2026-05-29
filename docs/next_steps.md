# Next Steps

## Phase 2 Build Priorities

### 1. Add ClinicalTrials.gov tool

Goal:

- retrieve active / recruiting trials
- extract trial title, phase, status, condition, intervention, and URL

Why it matters:

- makes the project feel like a true healthcare research assistant
- supports AI agent, AI application, and healthcare AI internship narratives

### 2. Add openFDA safety tool

Goal:

- retrieve public drug adverse event / safety information
- summarize signal patterns without making medical claims

Why it matters:

- adds regulatory/public health evidence
- creates a stronger multi-source reasoning workflow

### 3. Add a routing layer

Goal:

- detect whether a question is more about literature, trials, or safety
- decide which tools to call

Why it matters:

- this is where the project starts becoming an actual agent system

### 4. Add evaluation set

Goal:

- create 15 to 20 representative healthcare queries
- compare output quality and source usefulness

Metrics to consider:

- retrieval relevance
- citation grounding
- answer completeness
- tool routing correctness

### 5. Add demo UI

Goal:

- build a Streamlit interface
- make the project easy to show in interviews

## Recommended Build Order

1. ClinicalTrials.gov integration
2. unified result schemas
3. routing layer
4. openFDA integration
5. evaluation set
6. Streamlit demo


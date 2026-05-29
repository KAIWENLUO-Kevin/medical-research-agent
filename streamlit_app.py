from __future__ import annotations

from datetime import datetime

import streamlit as st

from app.orchestrator import run_research_bundle
from app.report import bundle_to_report, render_markdown_report, render_text_report
from app.trace import AgentTrace


st.set_page_config(
    page_title="Medical Research and Trial Agent",
    page_icon="🧠",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .stMarkdown h1 { margin-bottom: 0.25rem; }
    .stAlert { border-radius: 0.75rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Medical Research and Trial Agent")
st.caption("A healthcare-focused AI agent for PubMed, ClinicalTrials.gov, and openFDA evidence retrieval.")

if "history" not in st.session_state:
    st.session_state["history"] = []
if "query_input" not in st.session_state:
    st.session_state["query_input"] = "semaglutide safety signals"
if "sort_mode" not in st.session_state:
    st.session_state["sort_mode"] = "Relevance"

with st.sidebar:
    st.header("Query Settings")
    max_results = st.slider("Max results per source", min_value=1, max_value=5, value=3)
    sort_mode = st.radio(
        "Sort mode",
        options=["Relevance", "Title", "Score"],
        index=0,
        horizontal=False,
    )
    st.session_state["sort_mode"] = sort_mode
    st.markdown("### Examples")
    for label, value in [
        ("Glioblastoma trial", "glioblastoma clinical trial safety"),
        ("Semaglutide safety", "semaglutide safety signals"),
        ("Pembrolizumab evidence", "pembrolizumab trial evidence"),
    ]:
        if st.button(label, use_container_width=True):
            st.session_state["query_input"] = value
    st.markdown(
        "Use queries such as:\n"
        "- glioblastoma clinical trial safety\n"
        "- semaglutide safety signals\n"
        "- pembrolizumab trial evidence"
    )

query = st.text_input(
    "Enter a disease, drug, or research question",
    value=st.session_state["query_input"],
    key="query_input",
)

run_clicked = st.button("Run agent", type="primary")


@st.cache_data(ttl=300, show_spinner=False)
def run_query(query_text: str, max_results_value: int):
    trace = AgentTrace(query=query_text)
    bundle = run_research_bundle(query_text, max_results=max_results_value, trace=trace)
    report = bundle_to_report(bundle)
    return bundle, report, trace


def sort_items(items, mode: str):
    if mode == "Title":
        return sorted(items, key=lambda item: item.title.lower())
    if mode == "Score":
        return sorted(items, key=lambda item: (-item.score, item.title.lower()))
    return items


if run_clicked and query.strip():
    with st.spinner("Searching literature, trials, and safety sources..."):
        bundle, report, trace = run_query(query.strip(), max_results)

    st.session_state["history"].insert(
        0,
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "query": query.strip(),
            "intent": bundle.intent,
            "sections": len(report.sections),
            "items": report.total_items,
            "citation_coverage": report.citation_coverage,
            "warning_count": len(bundle.warnings),
            "trace": trace.to_lines(),
        },
    )
    st.session_state["history"] = st.session_state["history"][:10]

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Unified Report")
        metric_cols = st.columns(4)
        metric_cols[0].metric("Total sections", len(report.sections))
        metric_cols[1].metric("Total items", report.total_items)
        metric_cols[2].metric("Citation coverage", f"{report.citation_coverage:.0%}")
        metric_cols[3].metric("Sort mode", st.session_state["sort_mode"])

        if report.comparison_rows:
            st.markdown("#### Source Comparison")
            comp_cols = st.columns(min(3, len(report.comparison_rows)))
            for idx, row in enumerate(report.comparison_rows[:3]):
                with comp_cols[idx]:
                    st.metric(row.title, f"{row.returned}/{row.available}", f"top {row.top_score}")
                    st.caption(f"Coverage: {row.coverage:.0%}")
                    if row.note:
                        st.caption(row.note)

        for section in report.sections:
            with st.container(border=True):
                st.markdown(f"#### {section.title}")
                st.caption(section.summary)
                if section.note:
                    st.info(section.note)
                for item in sort_items(section.items, st.session_state["sort_mode"]):
                    with st.expander(f"{item.label}. {item.title}", expanded=False):
                        if item.subtitle:
                            st.markdown(f"**Link:** {item.subtitle}")
                        st.caption(f"Match score: {item.score} | {item.rationale}")
                        for detail in item.details:
                            st.markdown(f"- {detail}")

    with right:
        st.subheader("At a Glance")
        st.metric("Intent", bundle.intent)
        st.metric("Warnings", len(bundle.warnings))
        st.metric("Sources returned", len(report.sections))
        st.metric("Warning rate", f"{report.warning_rate:.2f}")
        if report.comparison_rows:
            st.markdown("### Source Ranking")
            for row in report.comparison_rows:
                st.write(f"{row.title}: score {row.top_score}, coverage {row.coverage:.0%}")
        if bundle.warnings:
            st.warning("\n".join(bundle.warnings))
        else:
            st.success("No warnings for this query.")
        st.download_button(
            "Download markdown report",
            data=render_markdown_report(report),
            file_name="medical_research_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
        st.download_button(
            "Download text report",
            data=render_text_report(report),
            file_name="medical_research_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()
    st.subheader("Recent Runs")
    for record in st.session_state["history"]:
        with st.expander(f"{record['timestamp']} - {record['query']}", expanded=False):
            st.write(
                f"Intent: {record['intent']} | Sections: {record['sections']} | "
                f"Items: {record['items']} | Citation coverage: {record['citation_coverage']:.0%}"
            )
            if record["trace"]:
                st.code("\n".join(record["trace"]), language="text")
else:
    st.info("Enter a query and click 'Run agent' to generate a grounded evidence report.")

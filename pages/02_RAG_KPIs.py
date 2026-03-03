"""RAG KPIs page - Document and retrieval metrics."""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import run_query
from lib.queries import (
    QUERY_DOCUMENTS_COUNT,
    QUERY_CHUNKS_COUNT,
    QUERY_AVG_CHUNKS_PER_DOC,
    QUERY_CITATION_COVERAGE,
    QUERY_TOP_QUESTIONS
)
from lib.charts import render_kpi_card, render_gauge, render_table
from lib.utils import format_number, format_percentage

st.set_page_config(page_title="RAG KPIs", page_icon="📚", layout="wide")

st.title("📚 RAG KPIs")
st.markdown("Document ingestion and retrieval-augmented generation metrics")

st.divider()

# KPI Cards
st.subheader("📄 Document & Chunk Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    docs_df = run_query(QUERY_DOCUMENTS_COUNT)
    docs_count = docs_df['total'].iloc[0] if not docs_df.empty else 0
    render_kpi_card("Total Documents", format_number(docs_count, 0))

with col2:
    chunks_df = run_query(QUERY_CHUNKS_COUNT)
    chunks_count = chunks_df['total'].iloc[0] if not chunks_df.empty else 0
    render_kpi_card("Total Chunks", format_number(chunks_count, 0))

with col3:
    avg_chunks_df = run_query(QUERY_AVG_CHUNKS_PER_DOC)
    avg_chunks = avg_chunks_df['avg_chunks'].iloc[0] if not avg_chunks_df.empty else 0
    render_kpi_card("Avg Chunks/Doc", format_number(avg_chunks, 1))

with col4:
    coverage_df = run_query(QUERY_CITATION_COVERAGE)
    coverage = coverage_df['coverage_pct'].iloc[0] if not coverage_df.empty else 0
    render_kpi_card("Citation Coverage", format_percentage(coverage if coverage else 0))

st.divider()

# Citation coverage gauge
st.subheader("🎯 Citation Coverage")
st.markdown("Percentage of /ask and /agent/run responses with at least 1 citation")

coverage_df = run_query(QUERY_CITATION_COVERAGE)

if not coverage_df.empty and coverage_df['coverage_pct'].iloc[0] is not None:
    coverage_value = float(coverage_df['coverage_pct'].iloc[0])
    render_gauge(
        value=coverage_value,
        title="Citation Coverage %",
        max_value=100,
        height=300
    )
else:
    st.info("📈 No citation data available yet")

st.divider()

# Top questions
st.subheader("❓ Top Questions")
st.markdown("Most frequently asked questions")

questions_df = run_query(QUERY_TOP_QUESTIONS)

if not questions_df.empty:
    # Format the dataframe
    questions_df.columns = ['Question', 'Count']
    render_table(questions_df, height=400)
else:
    st.info("📈 No question data available yet")

st.divider()

# Document ingestion status
st.subheader("📊 Ingestion Status")

col1, col2 = st.columns(2)

with col1:
    st.metric("Documents Ingested", format_number(docs_count, 0))
    if docs_count > 0:
        st.success("✅ Documents are being ingested")
    else:
        st.warning("⚠️ No documents ingested yet. Use /ingest endpoint to add documents.")

with col2:
    st.metric("Chunks Generated", format_number(chunks_count, 0))
    if chunks_count > 0:
        st.success("✅ Chunks are being generated for vector search")
    else:
        st.info("📄 Chunks will be generated automatically when documents are ingested")

st.divider()

# Refresh button
if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

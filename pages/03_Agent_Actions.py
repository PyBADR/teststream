"""Agent Actions page - Agent decisions and outcomes."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import run_query
from lib.queries import (
    QUERY_AGENT_ALLOW_DENY,
    QUERY_DENY_REASONS,
    QUERY_DECISIONS_COUNT,
    QUERY_TICKETS_CREATED,
    QUERY_CONFIDENCE_HISTOGRAM,
    QUERY_RECENT_DECISIONS
)
from lib.charts import (
    render_kpi_card,
    render_pie_chart,
    render_bar_chart,
    render_histogram,
    render_table
)
from lib.utils import format_number

st.set_page_config(page_title="Agent Actions", page_icon="🤖", layout="wide")

st.title("🤖 Agent Actions")
st.markdown("Agent decision outcomes, confidence scores, and ticket creation")

st.divider()

# KPI Cards
st.subheader("📈 Agent Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    decisions_df = run_query(QUERY_DECISIONS_COUNT)
    decisions = decisions_df['total'].iloc[0] if not decisions_df.empty else 0
    render_kpi_card("Total Decisions", format_number(decisions, 0))

with col2:
    allow_deny_df = run_query(QUERY_AGENT_ALLOW_DENY)
    allowed = allow_deny_df[allow_deny_df['action_status'] == 'allowed']['count'].sum() if not allow_deny_df.empty else 0
    render_kpi_card("Allowed Actions", format_number(allowed, 0))

with col3:
    denied = allow_deny_df[allow_deny_df['action_status'] == 'denied']['count'].sum() if not allow_deny_df.empty else 0
    render_kpi_card("Denied Actions", format_number(denied, 0))

with col4:
    tickets_df = run_query(QUERY_TICKETS_CREATED)
    tickets = tickets_df['total'].iloc[0] if not tickets_df.empty else 0
    render_kpi_card("Tickets Created", format_number(tickets, 0))

st.divider()

# Allowed vs Denied
col1, col2 = st.columns(2)

with col1:
    st.subheader("✅❌ Allowed vs Denied")
    
    allow_deny_df = run_query(QUERY_AGENT_ALLOW_DENY)
    
    if not allow_deny_df.empty:
        render_pie_chart(
            allow_deny_df,
            names_col="action_status",
            values_col="count",
            title="Action Status Distribution",
            height=350
        )
    else:
        st.info("📈 No agent action data available")

with col2:
    st.subheader("🚫 Deny Reasons")
    
    deny_reasons_df = run_query(QUERY_DENY_REASONS)
    
    if not deny_reasons_df.empty:
        render_bar_chart(
            deny_reasons_df,
            x_col="deny_reason",
            y_col="count",
            title="Top Deny Reasons",
            height=350
        )
    else:
        st.info("📈 No deny reason data available")

st.divider()

# Confidence histogram
st.subheader("🎯 Confidence Score Distribution")
st.markdown("Distribution of agent confidence scores for decisions")

confidence_df = run_query(QUERY_CONFIDENCE_HISTOGRAM)

if not confidence_df.empty:
    # Convert to proper format for histogram
    confidence_df['confidence_bucket'] = confidence_df['confidence_bucket'].astype(float)
    
    render_bar_chart(
        confidence_df,
        x_col="confidence_bucket",
        y_col="count",
        title="Confidence Score Buckets",
        height=350
    )
else:
    st.info("📈 No confidence score data available")

st.divider()

# Recent decisions table
st.subheader("📝 Recent Decisions")
st.markdown("Latest agent decisions with status and confidence")

recent_df = run_query(QUERY_RECENT_DECISIONS)

if not recent_df.empty:
    # Format the dataframe
    display_df = recent_df.copy()
    display_df.columns = ['ID', 'User ID', 'Status', 'Confidence', 'Created At']
    
    # Format created_at
    if 'Created At' in display_df.columns:
        display_df['Created At'] = pd.to_datetime(display_df['Created At']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    render_table(display_df, height=400)
    
    # Export button
    from lib.utils import export_to_csv
    export_to_csv(display_df, "recent_decisions.csv")
else:
    st.info("📈 No recent decisions available")

st.divider()

# Refresh button
if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

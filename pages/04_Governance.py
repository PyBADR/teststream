"""Governance page - OPA policy checks and checklist validation."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import run_query
from lib.queries import (
    QUERY_ROLE_ACTION_OUTCOMES,
    QUERY_OPA_TREND,
    QUERY_CHECKLIST_FAILURES
)
from lib.charts import (
    render_stacked_bar,
    render_bar_chart,
    render_table
)

st.set_page_config(page_title="Governance", page_icon="🛡️", layout="wide")

st.title("🛡️ Governance")
st.markdown("OPA policy enforcement and checklist validation metrics")

st.divider()

# OPA trend over time
st.subheader("📈 OPA Allow/Deny Trend (Last 24 Hours)")
st.markdown("Hourly breakdown of allowed vs denied actions")

opa_trend_df = run_query(QUERY_OPA_TREND)

if not opa_trend_df.empty:
    render_stacked_bar(
        opa_trend_df,
        x_col="hour",
        y_col="count",
        color_col="action_status",
        title="OPA Decisions Over Time",
        height=400
    )
else:
    st.info("📈 No OPA trend data available for the last 24 hours")

st.divider()

# Role-based outcomes matrix
st.subheader("👥 Role-Based Action Outcomes")
st.markdown("Action outcomes by user role (viewer vs operator)")

role_outcomes_df = run_query(QUERY_ROLE_ACTION_OUTCOMES)

if not role_outcomes_df.empty:
    # Pivot the data for better visualization
    pivot_df = role_outcomes_df.pivot_table(
        index='user_id',
        columns='action_status',
        values='count',
        fill_value=0
    ).reset_index()
    
    st.dataframe(pivot_df, use_container_width=True, height=300)
    
    # Also show as bar chart
    render_bar_chart(
        role_outcomes_df,
        x_col="user_id",
        y_col="count",
        title="Actions by User",
        height=350
    )
else:
    st.info("📈 No role-based outcome data available")

st.divider()

# Checklist failures
st.subheader("☑️ Checklist Validation Failures")
st.markdown("Distribution of failed checklist controls")

checklist_df = run_query(QUERY_CHECKLIST_FAILURES)

if not checklist_df.empty:
    render_bar_chart(
        checklist_df,
        x_col="failed_control",
        y_col="count",
        title="Failed Controls",
        orientation="h",
        height=400
    )
    
    # Also show as table
    st.subheader("📊 Failed Controls Detail")
    display_df = checklist_df.copy()
    display_df.columns = ['Failed Control', 'Count']
    render_table(display_df, height=300)
else:
    st.info("📈 No checklist failure data available. This is expected if checklist validation is not yet implemented or all checks are passing.")

st.divider()

# Governance summary
st.subheader("📊 Governance Summary")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### OPA Policy Enforcement")
    st.markdown("""
    - **Viewer role**: Denied from creating tickets
    - **Operator role**: Allowed to create tickets
    - All actions are logged with trace_id for audit
    """)

with col2:
    st.markdown("### Checklist Validation")
    st.markdown("""
    - Context length validation
    - Required field validation
    - Business rule enforcement
    - Failed controls are logged and reported
    """)

st.divider()

# Refresh button
if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

"""Overview page - Executive KPIs and high-level metrics."""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import run_query
from lib.queries import (
    QUERY_TOTAL_REQUESTS,
    QUERY_REQUESTS_LAST_24H,
    QUERY_REQUESTS_TIMESERIES_24H,
    QUERY_TOP_ENDPOINTS,
    QUERY_TOP_USERS,
    QUERY_AGENT_ALLOW_DENY,
    QUERY_TICKETS_CREATED
)
from lib.charts import (
    render_kpi_card,
    render_timeseries_chart,
    render_bar_chart,
    render_pie_chart
)
from lib.utils import format_number

st.set_page_config(page_title="Overview", page_icon="📊", layout="wide")

st.title("📊 Overview")
st.markdown("Executive KPIs and high-level platform metrics")

st.divider()

# KPI Cards
st.subheader("📈 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total_df = run_query(QUERY_TOTAL_REQUESTS)
    total = total_df['total'].iloc[0] if not total_df.empty else 0
    render_kpi_card("Total Requests", format_number(total, 0))

with col2:
    last_24h_df = run_query(QUERY_REQUESTS_LAST_24H)
    last_24h = last_24h_df['total'].iloc[0] if not last_24h_df.empty else 0
    render_kpi_card("Last 24 Hours", format_number(last_24h, 0))

with col3:
    allow_deny_df = run_query(QUERY_AGENT_ALLOW_DENY)
    if not allow_deny_df.empty:
        total_agent = allow_deny_df['count'].sum()
        denied = allow_deny_df[allow_deny_df['action_status'] == 'denied']['count'].sum()
        deny_rate = (denied / total_agent * 100) if total_agent > 0 else 0
    else:
        deny_rate = 0
    render_kpi_card("Deny Rate", f"{deny_rate:.1f}%")

with col4:
    tickets_df = run_query(QUERY_TICKETS_CREATED)
    tickets = tickets_df['total'].iloc[0] if not tickets_df.empty else 0
    render_kpi_card("Tickets Created", format_number(tickets, 0))

st.divider()

# Time-series chart
st.subheader("🕒 Requests Over Time (Last 24 Hours)")

timeseries_df = run_query(QUERY_REQUESTS_TIMESERIES_24H)

if not timeseries_df.empty:
    render_timeseries_chart(
        timeseries_df,
        x_col="hour",
        y_col="requests",
        title="Requests per Hour",
        height=350
    )
else:
    st.info("📈 No request data in the last 24 hours")

st.divider()

# Top endpoints and users
col1, col2 = st.columns(2)

with col1:
    st.subheader("🎯 Top Endpoints")
    endpoints_df = run_query(QUERY_TOP_ENDPOINTS)
    
    if not endpoints_df.empty:
        render_bar_chart(
            endpoints_df,
            x_col="endpoint",
            y_col="count",
            title="Most Requested Endpoints",
            height=350
        )
    else:
        st.info("📈 No endpoint data available")

with col2:
    st.subheader("👥 Top Users")
    users_df = run_query(QUERY_TOP_USERS)
    
    if not users_df.empty:
        render_bar_chart(
            users_df,
            x_col="user_id",
            y_col="count",
            title="Most Active Users",
            height=350
        )
    else:
        st.info("📈 No user data available")

st.divider()

# Agent outcomes
st.subheader("🤖 Agent Outcomes")

allow_deny_df = run_query(QUERY_AGENT_ALLOW_DENY)

if not allow_deny_df.empty:
    render_pie_chart(
        allow_deny_df,
        names_col="action_status",
        values_col="count",
        title="Allowed vs Denied Actions",
        height=350
    )
else:
    st.info("📈 No agent outcome data available")

st.divider()

# Refresh button
if st.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

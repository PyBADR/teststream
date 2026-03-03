"""
DecisionDesk Dashboard - Home Page
Executive-grade Streamlit dashboard for RAG KPIs, agent outcomes, governance signals, and audit exploration.
"""
import streamlit as st
import requests
from datetime import datetime
import os

# Page config must be first Streamlit command
st.set_page_config(
    page_title="DecisionDesk Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import after page config
from lib.db import test_connection, get_connection_status
from lib.queries import (
    get_total_requests, get_requests_last_24h, get_agent_allow_deny_counts,
    get_tickets_created_count, get_recent_audit_logs
)
from lib.charts import render_kpi_card, render_status_indicator
from lib.utils import get_api_base_url, safe_api_call

# Custom CSS for executive styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6B7280;
        margin-bottom: 2rem;
    }
    .kpi-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
    }
    .status-good { color: #10B981; }
    .status-bad { color: #EF4444; }
    .status-warning { color: #F59E0B; }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/decision.png", width=80)
    st.title("DecisionDesk")
    st.markdown("---")
    
    # Environment Status
    st.subheader("🔌 Environment Status")
    
    # Database connection
    db_status = get_connection_status()
    if db_status["connected"]:
        st.success("✅ PostgreSQL Connected")
    else:
        st.error(f"❌ PostgreSQL: {db_status['error']}")
    
    # API Health
    api_url = get_api_base_url()
    try:
        resp = requests.get(f"{api_url}/health", timeout=3)
        if resp.status_code == 200:
            st.success("✅ API Healthy")
        else:
            st.warning(f"⚠️ API: {resp.status_code}")
    except Exception as e:
        st.error(f"❌ API Unreachable")
    
    st.markdown("---")
    
    # Demo Mode Toggle
    demo_mode = st.toggle("🎬 Demo Mode", value=False, help="Quick overview for presentations")
    
    st.markdown("---")
    st.caption(f"Last refresh: {datetime.now().strftime('%H:%M:%S')}")
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

# Main Content
st.markdown('<p class="main-header">🎯 DecisionDesk Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Executive-grade visibility into RAG, Agent, Governance, and Audit operations</p>', unsafe_allow_html=True)

# Check database connection first
if not get_connection_status()["connected"]:
    st.error("⚠️ Database connection failed. Please check your PostgreSQL configuration.")
    st.info("""
    **Troubleshooting:**
    1. Ensure PostgreSQL is running: `docker compose up -d postgres`
    2. Check environment variables: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
    3. For local run: `export POSTGRES_HOST=localhost`
    4. For Docker: `POSTGRES_HOST=postgres` (set automatically)
    """)
    st.stop()

# Executive KPI Snapshot
st.subheader("📊 Executive KPI Snapshot")

col1, col2, col3, col4 = st.columns(4)

with col1:
    total = get_total_requests()
    render_kpi_card("Total Requests", total, "📈", "all-time")

with col2:
    last_24h = get_requests_last_24h()
    render_kpi_card("Last 24 Hours", last_24h, "⏰", "requests")

with col3:
    allow_deny = get_agent_allow_deny_counts()
    deny_rate = 0
    if allow_deny["total"] > 0:
        deny_rate = round((allow_deny["denied"] / allow_deny["total"]) * 100, 1)
    render_kpi_card("Deny Rate", f"{deny_rate}%", "🛡️", "governance")

with col4:
    tickets = get_tickets_created_count()
    render_kpi_card("Tickets Created", tickets, "🎫", "actions")

st.markdown("---")

# Demo Mode: Quick Overview
if demo_mode:
    st.subheader("🎬 Demo Mode - Quick Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Recent Activity")
        recent = get_recent_audit_logs(limit=10)
        if not recent.empty:
            # Highlight allow/deny
            def highlight_status(row):
                if row.get('action_status') == 'allowed':
                    return ['background-color: #D1FAE5'] * len(row)
                elif row.get('action_status') == 'denied':
                    return ['background-color: #FEE2E2'] * len(row)
                return [''] * len(row)
            
            display_cols = ['timestamp', 'user_id', 'endpoint', 'action_status']
            available_cols = [c for c in display_cols if c in recent.columns]
            if available_cols:
                st.dataframe(
                    recent[available_cols].head(10),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.dataframe(recent.head(10), use_container_width=True, hide_index=True)
        else:
            st.info("No audit logs yet. Run `make demo` to generate sample data.")
    
    with col2:
        st.markdown("### Governance Summary")
        allow_deny = get_agent_allow_deny_counts()
        
        if allow_deny["total"] > 0:
            import plotly.graph_objects as go
            fig = go.Figure(data=[go.Pie(
                labels=['Allowed', 'Denied'],
                values=[allow_deny['allowed'], allow_deny['denied']],
                hole=.4,
                marker_colors=['#10B981', '#EF4444']
            )])
            fig.update_layout(
                showlegend=True,
                height=300,
                margin=dict(t=20, b=20, l=20, r=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown(f"""
            **Key Insights:**
            - ✅ **{allow_deny['allowed']}** requests allowed
            - ❌ **{allow_deny['denied']}** requests denied
            - 🎯 Governance enforcement active
            """)
        else:
            st.info("No agent decisions yet.")
    
    st.markdown("---")
    st.success("💡 **Demo Tip:** Navigate to other pages using the sidebar for detailed views.")

# Navigation Cards
st.subheader("🧭 Quick Navigation")

nav_col1, nav_col2, nav_col3 = st.columns(3)

with nav_col1:
    st.markdown("""
    ### 📊 RAG KPIs
    Document ingestion, chunk statistics, and citation coverage metrics.
    """)
    
with nav_col2:
    st.markdown("""
    ### 🤖 Agent & Actions
    Decision outcomes, confidence scores, and ticket creation tracking.
    """)

with nav_col3:
    st.markdown("""
    ### 🛡️ Governance
    OPA policy enforcement, checklist validation, and role-based access.
    """)

nav_col4, nav_col5, nav_col6 = st.columns(3)

with nav_col4:
    st.markdown("""
    ### 📋 Audit Explorer
    Full audit trail with filters, JSON drilldown, and CSV export.
    """)

with nav_col5:
    st.markdown("""
    ### 🔧 Ops & Observability
    Health checks, Jaeger traces, MinIO console, and system status.
    """)

with nav_col6:
    st.markdown("""
    ### 📖 Documentation
    - [PROOF.md](../PROOF.md) - Verification
    - [DEMO.md](../DEMO.md) - Demo script
    - [RUNBOOK.md](../RUNBOOK.md) - Operations
    """)

# Footer
st.markdown("---")
st.caption("DecisionDesk Dashboard v1.0 | Built with Streamlit | © 2026")

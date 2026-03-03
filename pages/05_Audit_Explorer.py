"""Audit Explorer page - Searchable audit log with filters and export."""
import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import run_query
from lib.queries import build_audit_query, build_audit_count_query
from lib.utils import safe_json_display, export_to_csv, truncate_text

st.set_page_config(page_title="Audit Explorer", page_icon="🔍", layout="wide")

st.title("🔍 Audit Explorer")
st.markdown("Search and explore audit logs with filters and JSON drill-down")

st.divider()

# Filters in sidebar
st.sidebar.header("🔍 Filters")

user_id_filter = st.sidebar.text_input("User ID", placeholder="e.g., u_viewer")
endpoint_filter = st.sidebar.selectbox(
    "Endpoint",
    options=["", "/health", "/ingest", "/ask", "/agent/run", "/audit"],
    index=0
)
action_status_filter = st.sidebar.selectbox(
    "Action Status",
    options=["", "allowed", "denied"],
    index=0
)

# Date range filter
date_range_option = st.sidebar.selectbox(
    "Date Range",
    options=["Last 24 hours", "Last 7 days", "Last 30 days", "All time", "Custom"],
    index=0
)

start_date = None
end_date = None

if date_range_option == "Last 24 hours":
    start_date = datetime.now() - timedelta(hours=24)
    end_date = datetime.now()
elif date_range_option == "Last 7 days":
    start_date = datetime.now() - timedelta(days=7)
    end_date = datetime.now()
elif date_range_option == "Last 30 days":
    start_date = datetime.now() - timedelta(days=30)
    end_date = datetime.now()
elif date_range_option == "Custom":
    col1, col2 = st.sidebar.columns(2)
    with col1:
        start_date = st.date_input("Start Date")
    with col2:
        end_date = st.date_input("End Date")

# Pagination
page_size = st.sidebar.selectbox("Results per page", options=[10, 25, 50, 100], index=1)
page = st.sidebar.number_input("Page", min_value=1, value=1, step=1)

if st.sidebar.button("🔄 Reset Filters"):
    st.rerun()

st.divider()

# Build query with filters
query, params = build_audit_query(
    user_id=user_id_filter if user_id_filter else None,
    endpoint=endpoint_filter if endpoint_filter else None,
    action_status=action_status_filter if action_status_filter else None,
    start_date=start_date,
    end_date=end_date,
    limit=page_size,
    offset=(page - 1) * page_size
)

# Get total count for pagination
count_query, count_params = build_audit_count_query(
    user_id=user_id_filter if user_id_filter else None,
    endpoint=endpoint_filter if endpoint_filter else None,
    action_status=action_status_filter if action_status_filter else None,
    start_date=start_date,
    end_date=end_date
)

count_df = run_query(count_query, count_params)
total_results = count_df['total'].iloc[0] if not count_df.empty else 0
total_pages = (total_results + page_size - 1) // page_size

# Display results summary
st.subheader(f"📊 Results: {total_results} total | Page {page} of {total_pages}")

# Execute query
audit_df = run_query(query, params)

if not audit_df.empty:
    # Display summary table
    display_df = audit_df[['id', 'endpoint', 'user_id', 'action_status', 'trace_id', 'deny_reason', 'created_at']].copy()
    display_df['created_at'] = pd.to_datetime(display_df['created_at']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    st.dataframe(display_df, use_container_width=True, height=400)
    
    st.divider()
    
    # Row selection for drill-down
    st.subheader("🔍 Drill-Down: Select Row")
    
    selected_id = st.selectbox(
        "Select audit log ID to view details",
        options=audit_df['id'].tolist(),
        format_func=lambda x: f"ID {x} - {audit_df[audit_df['id'] == x]['endpoint'].iloc[0]}"
    )
    
    if selected_id:
        selected_row = audit_df[audit_df['id'] == selected_id].iloc[0]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📥 Request JSON")
            request_json = selected_row['request_json']
            st.code(safe_json_display(request_json), language="json")
        
        with col2:
            st.markdown("### 📤 Response JSON")
            response_json = selected_row['response_json']
            st.code(safe_json_display(response_json), language="json")
        
        # Metadata
        st.markdown("### 📊 Metadata")
        metadata_col1, metadata_col2, metadata_col3 = st.columns(3)
        
        with metadata_col1:
            st.metric("Trace ID", selected_row['trace_id'] or "N/A")
        
        with metadata_col2:
            st.metric("Action Status", selected_row['action_status'] or "N/A")
        
        with metadata_col3:
            st.metric("Deny Reason", selected_row['deny_reason'] or "N/A")
    
    st.divider()
    
    # Export button
    st.subheader("💾 Export")
    export_df = audit_df.copy()
    # Convert JSON columns to strings for CSV export
    export_df['request_json'] = export_df['request_json'].apply(safe_json_display)
    export_df['response_json'] = export_df['response_json'].apply(safe_json_display)
    export_to_csv(export_df, f"audit_export_page_{page}.csv")
    
else:
    st.info("🔍 No audit logs found matching the filters. Try adjusting your search criteria.")

st.divider()

# Pagination controls
if total_pages > 1:
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if page > 1:
            if st.button("⬅️ Previous"):
                st.query_params["page"] = str(page - 1)
                st.rerun()
    
    with col2:
        st.markdown(f"<center>Page {page} of {total_pages}</center>", unsafe_allow_html=True)
    
    with col3:
        if page < total_pages:
            if st.button("Next ➡️"):
                st.query_params["page"] = str(page + 1)
                st.rerun()

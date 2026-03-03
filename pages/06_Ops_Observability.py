"""Ops & Observability page - Health checks and external links."""
import streamlit as st
import sys
from pathlib import Path
import os
import requests

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.db import check_connection
from lib.utils import get_safe_env_display

st.set_page_config(page_title="Ops & Observability", page_icon="🔧", layout="wide")

st.title("🔧 Ops & Observability")
st.markdown("System health checks, external tool links, and environment info")

st.divider()

# Health checks
st.subheader("❤️ Health Checks")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Database Connection")
    if check_connection():
        st.success("✅ PostgreSQL connection is healthy")
    else:
        st.error("❌ PostgreSQL connection failed")

with col2:
    st.markdown("### API Health")
    api_base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    try:
        response = requests.get(f"{api_base_url}/health", timeout=5)
        if response.status_code == 200:
            st.success(f"✅ API is healthy (HTTP {response.status_code})")
            health_data = response.json()
            st.json(health_data)
        else:
            st.warning(f"⚠️ API returned HTTP {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"❌ API health check failed: {e}")

st.divider()

# External tool links
st.subheader("🔗 External Tools")

col1, col2, col3, col4 = st.columns(4)

with col1:
    jaeger_ui = os.getenv("JAEGER_UI", "http://localhost:16686")
    st.markdown(f"### [🔍 Jaeger UI]({jaeger_ui})")
    st.markdown("Distributed tracing")
    if st.button("🔗 Open Jaeger"):
        st.markdown(f'<meta http-equiv="refresh" content="0; url={jaeger_ui}" />', unsafe_allow_html=True)

with col2:
    minio_console = os.getenv("MINIO_CONSOLE", "http://localhost:9001")
    st.markdown(f"### [🗄️ MinIO Console]({minio_console})")
    st.markdown("Object storage")
    if st.button("🔗 Open MinIO"):
        st.markdown(f'<meta http-equiv="refresh" content="0; url={minio_console}" />', unsafe_allow_html=True)

with col3:
    swagger_url = os.getenv("SWAGGER_URL", f"{api_base_url}/docs")
    st.markdown(f"### [📚 Swagger UI]({swagger_url})")
    st.markdown("API documentation")
    if st.button("🔗 Open Swagger"):
        st.markdown(f'<meta http-equiv="refresh" content="0; url={swagger_url}" />', unsafe_allow_html=True)

with col4:
    api_health_url = f"{api_base_url}/health"
    st.markdown(f"### [❤️ API Health]({api_health_url})")
    st.markdown("Health endpoint")
    if st.button("🔗 Open Health"):
        st.markdown(f'<meta http-equiv="refresh" content="0; url={api_health_url}" />', unsafe_allow_html=True)

st.divider()

# Environment summary
st.subheader("🌍 Environment Summary")
st.markdown("Safe subset of environment variables (no passwords)")

env_display = get_safe_env_display()

env_df = [
    {"Variable": key, "Value": value}
    for key, value in env_display.items()
]

import pandas as pd
st.dataframe(pd.DataFrame(env_df), use_container_width=True, height=300)

st.divider()

# Quick links
st.subheader("🚀 Quick Actions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Refresh Health Checks"):
        st.rerun()

with col2:
    if st.button("📊 View Metrics"):
        st.switch_page("pages/01_Overview.py")

with col3:
    if st.button("🔍 View Audit Logs"):
        st.switch_page("pages/05_Audit_Explorer.py")

st.divider()

# System info
st.subheader("💻 System Information")

import platform
import sys

system_info = {
    "Python Version": sys.version.split()[0],
    "Platform": platform.platform(),
    "Streamlit Version": st.__version__,
}

for key, value in system_info.items():
    st.text(f"{key}: {value}")

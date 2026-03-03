"""Utility functions for Streamlit dashboard."""
import json
import os
import requests
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple


def safe_json_display(json_data: Any, max_depth: int = 3) -> str:
    """Safely format JSON data for display.
    
    Args:
        json_data: JSON data (dict, list, or string)
        max_depth: Maximum depth for pretty printing
        
    Returns:
        Formatted JSON string
    """
    try:
        if isinstance(json_data, str):
            json_data = json.loads(json_data)
        return json.dumps(json_data, indent=2, default=str)
    except Exception:
        return str(json_data)


def get_date_range_options():
    """Get common date range options.
    
    Returns:
        Dict of date range labels to (start_date, end_date) tuples
    """
    now = datetime.now()
    
    return {
        "Last 24 hours": (now - timedelta(hours=24), now),
        "Last 7 days": (now - timedelta(days=7), now),
        "Last 30 days": (now - timedelta(days=30), now),
        "Last 90 days": (now - timedelta(days=90), now),
        "All time": (None, None)
    }


def export_to_csv(df: pd.DataFrame, filename: str = "export.csv"):
    """Create a download button for DataFrame as CSV.
    
    Args:
        df: DataFrame to export
        filename: Default filename for download
    """
    if df.empty:
        st.warning("⚠️ No data to export")
        return
    
    csv = df.to_csv(index=False)
    
    st.download_button(
        label="💾 Download CSV",
        data=csv,
        file_name=filename,
        mime="text/csv"
    )


def get_safe_env_display() -> Dict[str, str]:
    """Get safe subset of environment variables for display.
    
    Returns:
        Dict of safe environment variables (no passwords)
    """
    safe_vars = [
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "API_BASE_URL",
        "JAEGER_UI",
        "MINIO_CONSOLE",
        "SWAGGER_URL"
    ]
    
    env_display = {}
    for var in safe_vars:
        value = os.getenv(var, "Not set")
        # Mask user if it looks sensitive
        if var == "POSTGRES_USER" and value not in ["Not set", "postgres"]:
            env_display[var] = value
        else:
            env_display[var] = value
    
    return env_display


def format_number(num: Optional[float], decimals: int = 2) -> str:
    """Format number with thousands separator.
    
    Args:
        num: Number to format
        decimals: Number of decimal places
        
    Returns:
        Formatted string
    """
    if num is None:
        return "N/A"
    
    if decimals == 0:
        return f"{int(num):,}"
    
    return f"{num:,.{decimals}f}"


def format_percentage(value: Optional[float], decimals: int = 1) -> str:
    """Format value as percentage.
    
    Args:
        value: Value to format (0-100)
        decimals: Number of decimal places
        
    Returns:
        Formatted percentage string
    """
    if value is None:
        return "N/A"
    
    return f"{value:.{decimals}f}%"


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to max length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."


def render_status_badge(status: str) -> str:
    """Render a colored status badge.
    
    Args:
        status: Status string (allowed, denied, etc.)
        
    Returns:
        HTML string for badge
    """
    colors = {
        "allowed": "green",
        "denied": "red",
        "pending": "orange",
        "error": "red"
    }
    
    color = colors.get(status.lower(), "gray")
    
    return f'<span style="background-color: {color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">{status}</span>'


def _get_setting(key: str, default: str = "") -> str:
    """Get setting from Streamlit secrets (cloud) or environment (local)."""
    try:
        # Try Streamlit secrets first (for Streamlit Cloud)
        if hasattr(st, 'secrets') and key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    # Fall back to environment variable
    return os.getenv(key, default)


def get_api_base_url() -> str:
    """Get the API base URL from environment or Streamlit secrets.
    
    Returns:
        API base URL string
    """
    return _get_setting("API_BASE_URL", "http://localhost:8000")


def safe_api_call(method: str, url: str, timeout: int = 3, **kwargs) -> Tuple[bool, Any]:
    """Make a safe API call with timeout and error handling.
    
    Args:
        method: HTTP method (GET, POST, etc.)
        url: Full URL to call
        timeout: Request timeout in seconds
        **kwargs: Additional arguments to pass to requests
        
    Returns:
        Tuple of (success: bool, response_data or error_message)
    """
    try:
        response = requests.request(method, url, timeout=timeout, **kwargs)
        response.raise_for_status()
        return True, response.json() if response.content else {}
    except requests.exceptions.Timeout:
        return False, "Request timed out"
    except requests.exceptions.ConnectionError:
        return False, "Connection failed"
    except requests.exceptions.HTTPError as e:
        return False, f"HTTP error: {e.response.status_code}"
    except Exception as e:
        return False, str(e)

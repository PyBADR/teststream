"""Database connector for Streamlit dashboard."""
import os
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError, ProgrammingError
from urllib.parse import quote_plus
import logging

logger = logging.getLogger(__name__)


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


@st.cache_resource
def get_engine():
    """Create and cache SQLAlchemy engine."""
    host = _get_setting("POSTGRES_HOST", "localhost")
    port = _get_setting("POSTGRES_PORT", "5432")
    db = _get_setting("POSTGRES_DB", "postgres")
    user = _get_setting("POSTGRES_USER", "postgres")
    password = _get_setting("POSTGRES_PASSWORD", "postgres")
    
    # URL-encode password to handle special characters
    encoded_password = quote_plus(password)
    connection_string = f"postgresql://{user}:{encoded_password}@{host}:{port}/{db}"
    
    try:
        engine = create_engine(connection_string, pool_pre_ping=True)
        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return engine
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return None


@st.cache_data(ttl=10)
def run_query(sql: str, params: dict = None) -> pd.DataFrame:
    """Execute SQL query and return results as DataFrame.
    
    Args:
        sql: SQL query string
        params: Optional parameters for parameterized queries
        
    Returns:
        pandas DataFrame with results, or empty DataFrame on error
    """
    engine = get_engine()
    
    if engine is None:
        return pd.DataFrame()
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            df = pd.DataFrame(result.fetchall(), columns=result.keys())
            return df
    except ProgrammingError as e:
        # Handle missing tables gracefully - UndefinedTable is a subclass of ProgrammingError
        logger.warning(f"Table does not exist yet or SQL error: {e}")
        return pd.DataFrame()
    except OperationalError as e:
        logger.error(f"Query failed: {sql}, Error: {e}")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Unexpected error: {sql}, Error: {e}")
        return pd.DataFrame()


def check_connection() -> bool:
    """Check if database connection is available.
    
    Returns:
        True if connection is successful, False otherwise
    """
    engine = get_engine()
    if engine is None:
        return False
    
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def test_connection() -> bool:
    """Test database connection. Alias for check_connection.
    
    Returns:
        True if connection is successful, False otherwise
    """
    return check_connection()


def get_connection_status() -> dict:
    """Get detailed database connection status.
    
    Returns:
        Dict with 'connected' (bool) and 'error' (str or None)
    """
    engine = get_engine()
    
    if engine is None:
        return {"connected": False, "error": "Failed to create database engine"}
    
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"connected": True, "error": None}
    except OperationalError as e:
        return {"connected": False, "error": str(e)}
    except Exception as e:
        return {"connected": False, "error": str(e)}

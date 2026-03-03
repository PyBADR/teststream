"""Chart and visualization utilities for Streamlit dashboard."""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional


def render_kpi_card(label: str, value: str, icon: Optional[str] = None, 
                   description: Optional[str] = None):
    """Render a KPI card with label, value, and optional icon.
    
    Args:
        label: KPI label
        value: KPI value (formatted string)
        icon: Optional emoji icon (displayed before value)
        description: Optional description (ignored, for compatibility)
    """
    display_value = f"{icon} {value}" if icon else str(value)
    st.metric(label=label, value=display_value)


def render_timeseries_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                           title: str, height: int = 400):
    """Render a time-series line chart.
    
    Args:
        df: DataFrame with time-series data
        x_col: Column name for x-axis (time)
        y_col: Column name for y-axis (values)
        title: Chart title
        height: Chart height in pixels
    """
    if df.empty:
        st.info("📈 No data available for time-series chart")
        return
    
    fig = px.line(
        df, 
        x=x_col, 
        y=y_col,
        title=title,
        labels={x_col: "Time", y_col: "Count"},
        template="plotly_white"
    )
    
    fig.update_traces(line_color="#1f77b4", line_width=2)
    fig.update_layout(height=height, hovermode="x unified")
    
    st.plotly_chart(fig, use_container_width=True)


def render_bar_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                    title: str, orientation: str = "v", height: int = 400):
    """Render a bar chart.
    
    Args:
        df: DataFrame with data
        x_col: Column name for x-axis
        y_col: Column name for y-axis
        title: Chart title
        orientation: 'v' for vertical, 'h' for horizontal
        height: Chart height in pixels
    """
    if df.empty:
        st.info("📈 No data available for bar chart")
        return
    
    fig = px.bar(
        df,
        x=x_col if orientation == "v" else y_col,
        y=y_col if orientation == "v" else x_col,
        title=title,
        orientation=orientation,
        template="plotly_white"
    )
    
    fig.update_traces(marker_color="#1f77b4")
    fig.update_layout(height=height, showlegend=False)
    
    st.plotly_chart(fig, use_container_width=True)


def render_pie_chart(df: pd.DataFrame, names_col: str, values_col: str,
                    title: str, height: int = 400):
    """Render a pie chart.
    
    Args:
        df: DataFrame with data
        names_col: Column name for labels
        values_col: Column name for values
        title: Chart title
        height: Chart height in pixels
    """
    if df.empty:
        st.info("📈 No data available for pie chart")
        return
    
    fig = px.pie(
        df,
        names=names_col,
        values=values_col,
        title=title,
        template="plotly_white"
    )
    
    fig.update_layout(height=height)
    
    st.plotly_chart(fig, use_container_width=True)


def render_histogram(df: pd.DataFrame, x_col: str, title: str, 
                    nbins: int = 20, height: int = 400):
    """Render a histogram.
    
    Args:
        df: DataFrame with data
        x_col: Column name for histogram
        title: Chart title
        nbins: Number of bins
        height: Chart height in pixels
    """
    if df.empty:
        st.info("📈 No data available for histogram")
        return
    
    fig = px.histogram(
        df,
        x=x_col,
        title=title,
        nbins=nbins,
        template="plotly_white"
    )
    
    fig.update_traces(marker_color="#1f77b4")
    fig.update_layout(height=height, showlegend=False)
    
    st.plotly_chart(fig, use_container_width=True)


def render_gauge(value: float, title: str, max_value: float = 100,
                height: int = 300):
    """Render a gauge chart.
    
    Args:
        value: Current value
        title: Chart title
        max_value: Maximum value for gauge
        height: Chart height in pixels
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        title={'text': title},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [None, max_value]},
            'bar': {'color': "#1f77b4"},
            'steps': [
                {'range': [0, max_value * 0.5], 'color': "lightgray"},
                {'range': [max_value * 0.5, max_value * 0.75], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_value * 0.9
            }
        }
    ))
    
    fig.update_layout(height=height)
    
    st.plotly_chart(fig, use_container_width=True)


def render_stacked_bar(df: pd.DataFrame, x_col: str, y_col: str, 
                      color_col: str, title: str, height: int = 400):
    """Render a stacked bar chart.
    
    Args:
        df: DataFrame with data
        x_col: Column name for x-axis
        y_col: Column name for y-axis
        color_col: Column name for color grouping
        title: Chart title
        height: Chart height in pixels
    """
    if df.empty:
        st.info("📈 No data available for stacked bar chart")
        return
    
    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        title=title,
        template="plotly_white",
        barmode="stack"
    )
    
    fig.update_layout(height=height)
    
    st.plotly_chart(fig, use_container_width=True)


def render_table(df: pd.DataFrame, title: Optional[str] = None, height: int = 400):
    """Render a data table.
    
    Args:
        df: DataFrame to display
        title: Optional title
        height: Table height in pixels
    """
    if title:
        st.subheader(title)
    
    if df.empty:
        st.info("📊 No data available")
        return
    
    st.dataframe(df, height=height, use_container_width=True)


def render_status_indicator(ok: bool, label: str, details: Optional[str] = None):
    """Render a status indicator with icon and optional details.
    
    Args:
        ok: True for success/green, False for error/red
        label: Status label text
        details: Optional details text
    """
    if ok:
        icon = "✅"
        color = "#10B981"
    else:
        icon = "❌"
        color = "#EF4444"
    
    st.markdown(
        f'<div style="display: flex; align-items: center; gap: 8px;">'
        f'<span style="font-size: 1.2rem;">{icon}</span>'
        f'<span style="color: {color}; font-weight: 600;">{label}</span>'
        f'</div>',
        unsafe_allow_html=True
    )
    
    if details:
        st.caption(details)

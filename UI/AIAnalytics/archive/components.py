"""
Reusable UI Components
=====================

Common UI components that can be reused across pages.
Includes metrics, charts, cards, and other display elements.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, List, Optional, Union, Any
from datetime import datetime

from config.settings import COLOR_SCHEMES, CHART_COLORS, NUMBER_FORMATS

# =====================================
# Metric Components
# =====================================

def metric_card(title: str, value: Union[str, int, float], 
                delta: Optional[str] = None, delta_color: str = "normal",
                help_text: Optional[str] = None):
    """
    Create a styled metric card
    
    Args:
        title: Metric title/label
        value: Metric value to display
        delta: Optional delta/change indicator
        delta_color: Color of delta (normal, inverse, off)
        help_text: Optional help tooltip text
    """
    if delta:
        st.metric(
            label=title,
            value=value,
            delta=delta,
            delta_color=delta_color,
            help=help_text
        )
    else:
        st.metric(label=title, value=value, help=help_text)

def kpi_row(metrics: List[Dict]):
    """
    Create a row of KPI metrics
    
    Args:
        metrics: List of metric dictionaries with keys: title, value, delta (optional)
    
    Example:
        metrics = [
            {"title": "Revenue", "value": "$1,234", "delta": "+5%"},
            {"title": "Customers", "value": "456", "delta": "+12"}
        ]
    """
    if not metrics:
        return
    
    cols = st.columns(len(metrics))
    for i, metric in enumerate(metrics):
        with cols[i]:
            metric_card(**metric)

def business_insight_card(title: str, message: str, card_type: str = "info",
                         icon: Optional[str] = None):
    """
    Create a business insight card with styled messaging
    
    Args:
        title: Card title
        message: Insight message
        card_type: Type of card (info, success, warning, error)
        icon: Optional emoji icon
    """
    card_functions = {
        "info": st.info,
        "success": st.success,
        "warning": st.warning,
        "error": st.error
    }
    
    card_func = card_functions.get(card_type, st.info)
    
    display_title = f"{icon} **{title}**" if icon else f"💡 **{title}**"
    card_func(f"{display_title}: {message}")

def priority_alert_card(title: str, message: str, priority: str = "medium",
                       action_required: bool = False):
    """
    Create a priority alert card with appropriate styling
    
    Args:
        title: Alert title
        message: Alert message
        priority: Priority level (critical, high, medium, low)
        action_required: Whether immediate action is required
    """
    priority_config = {
        "critical": {"func": st.error, "emoji": "🚨", "color": "#DC3545"},
        "high": {"func": st.warning, "emoji": "⚠️", "color": "#FD7E14"},
        "medium": {"func": st.info, "emoji": "ℹ️", "color": "#17A2B8"},
        "low": {"func": st.success, "emoji": "✅", "color": "#28A745"}
    }
    
    config = priority_config.get(priority, priority_config["medium"])
    
    action_text = " **IMMEDIATE ACTION REQUIRED**" if action_required else ""
    display_message = f"{config['emoji']} **{title}**{action_text}: {message}"
    
    config["func"](display_message)

# =====================================
# Chart Components
# =====================================

def create_line_chart(data: Union[pd.DataFrame, Dict], x_col: str, y_col: str, 
                     title: str, color: Optional[str] = None,
                     height: int = 400, show_markers: bool = True):
    """
    Create a standardized line chart
    
    Args:
        data: DataFrame or dictionary with chart data
        x_col: Column name for x-axis
        y_col: Column name for y-axis
        title: Chart title
        color: Custom color (uses theme default if None)
        height: Chart height in pixels
        show_markers: Whether to show data point markers
    
    Returns:
        Plotly figure object
    """
    if isinstance(data, dict):
        data = pd.DataFrame(data)
    
    fig = px.line(
        data, 
        x=x_col, 
        y=y_col, 
        title=title,
        markers=show_markers,
        line_shape='spline'
    )
    
    chart_color = color or COLOR_SCHEMES["primary"]
    fig.update_traces(
        line_color=chart_color,
        marker_color=chart_color,
        marker_size=8 if show_markers else 0
    )
    
    fig.update_layout(
        height=height,
        showlegend=False,
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    
    return fig

def create_bar_chart(data: Union[pd.DataFrame, Dict], x_col: str, y_col: str, 
                    title: str, orientation: str = 'v', 
                    color_scale: str = 'Blues', height: int = 400):
    """
    Create a standardized bar chart
    
    Args:
        data: Chart data
        x_col: X-axis column
        y_col: Y-axis column  
        title: Chart title
        orientation: Chart orientation ('v' for vertical, 'h' for horizontal)
        color_scale: Color scale name
        height: Chart height
    
    Returns:
        Plotly figure object
    """
    if isinstance(data, dict):
        data = pd.DataFrame(data)
    
    if orientation == 'h':
        fig = px.bar(
            data, 
            x=y_col, 
            y=x_col, 
            orientation='h',
            title=title,
            color=y_col,
            color_continuous_scale=color_scale
        )
    else:
        fig = px.bar(
            data, 
            x=x_col, 
            y=y_col, 
            title=title,
            color=y_col,
            color_continuous_scale=color_scale
        )
    
    fig.update_layout(
        height=height, 
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    return fig

def create_pie_chart(values: List, names: List, title: str, 
                    hole: float = 0.4, height: int = 400):
    """
    Create a standardized pie/donut chart
    
    Args:
        values: List of values
        names: List of category names
        title: Chart title
        hole: Size of center hole (0 = pie, 0.4 = donut)
        height: Chart height
    
    Returns:
        Plotly figure object
    """
    fig = px.pie(
        values=values,
        names=names,
        title=title,
        hole=hole,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition='inside', 
        textinfo='percent+label',
        textfont_size=12
    )
    
    fig.update_layout(
        height=height,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5)
    )
    
    return fig

def create_gauge_chart(value: float, title: str, max_value: float = 100,
                      min_value: float = 0, threshold_ranges: Dict = None):
    """
    Create a gauge chart for KPI visualization
    
    Args:
        value: Current value to display
        title: Chart title
        max_value: Maximum value on gauge
        min_value: Minimum value on gauge
        threshold_ranges: Dict with ranges like {"good": [0, 30], "warning": [30, 70], "danger": [70, 100]}
    
    Returns:
        Plotly figure object
    """
    if threshold_ranges is None:
        threshold_ranges = {
            "good": [0, 40],
            "warning": [40, 70], 
            "danger": [70, 100]
        }
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = value,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title},
        delta = {'reference': max_value * 0.5},
        gauge = {
            'axis': {'range': [None, max_value]},
            'bar': {'color': COLOR_SCHEMES["primary"]},
            'steps': [
                {'range': threshold_ranges["good"], 'color': COLOR_SCHEMES["success"]},
                {'range': threshold_ranges["warning"], 'color': COLOR_SCHEMES["warning"]},
                {'range': threshold_ranges["danger"], 'color': COLOR_SCHEMES["danger"]}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': value
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def create_heatmap(data: pd.DataFrame, title: str, x_col: str = None, 
                  y_col: str = None, value_col: str = None):
    """
    Create a heatmap visualization
    
    Args:
        data: DataFrame with data
        title: Chart title
        x_col: Column for x-axis
        y_col: Column for y-axis  
        value_col: Column for cell values
    
    Returns:
        Plotly figure object
    """
    if x_col and y_col and value_col:
        # Pivot data for heatmap
        pivot_data = data.pivot(index=y_col, columns=x_col, values=value_col)
    else:
        # Use data as-is (assumes it's already in matrix form)
        pivot_data = data
    
    fig = px.imshow(
        pivot_data,
        title=title,
        color_continuous_scale='RdYlBu_r',
        aspect='auto'
    )
    
    fig.update_layout(
        height=400,
        xaxis_title=x_col.replace('_', ' ').title() if x_col else "X Axis",
        yaxis_title=y_col.replace('_', ' ').title() if y_col else "Y Axis"
    )
    
    return fig

# =====================================
# Data Display Components
# =====================================

def enhanced_dataframe(df: pd.DataFrame, title: str = None, 
                      max_rows: int = 100, searchable: bool = True,
                      downloadable: bool = True):
    """
    Create an enhanced dataframe display with search and download functionality
    
    Args:
        df: DataFrame to display
        title: Optional title
        max_rows: Maximum rows to display
        searchable: Enable search functionality
        downloadable: Enable download button
    """
    if title:
        st.subheader(title)
    
    if searchable and len(df) > 10:
        search_term = st.text_input("🔍 Search data...", key=f"search_{id(df)}")
        if search_term:
            # Search across all string columns
            string_cols = df.select_dtypes(include=['object', 'string']).columns
            mask = df[string_cols].astype(str).apply(
                lambda x: x.str.contains(search_term, case=False, na=False)
            ).any(axis=1)
            df = df[mask]
    
    # Display row count
    st.write(f"Showing {len(df)} rows")
    
    # Display dataframe
    st.dataframe(df.head(max_rows), use_container_width=True)
    
    if len(df) > max_rows:
        st.info(f"Note: Only showing first {max_rows} rows. Use download button to get complete data.")
    
    if downloadable:
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

def progress_bar_with_text(value: float, max_value: float = 100, 
                          label: str = "Progress", color: str = None):
    """
    Create a progress bar with text overlay
    
    Args:
        value: Current progress value
        max_value: Maximum value
        label: Progress label
        color: Progress bar color
    """
    percentage = min(value / max_value, 1.0) if max_value > 0 else 0
    
    st.write(f"**{label}**: {value:.1f} / {max_value:.1f} ({percentage:.1%})")
    st.progress(percentage)

def comparison_cards(data: List[Dict], title: str = None):
    """
    Create comparison cards for displaying multiple metrics side by side
    
    Args:
        data: List of dictionaries with comparison data
        title: Optional section title
    
    Example:
        data = [
            {"title": "This Month", "value": "1,234", "change": "+12%", "color": "green"},
            {"title": "Last Month", "value": "1,100", "change": "+5%", "color": "blue"}
        ]
    """
    if title:
        st.subheader(title)
    
    cols = st.columns(len(data))
    
    for i, item in enumerate(data):
        with cols[i]:
            color = item.get("color", "blue")
            
            st.markdown(f"""
            <div style="
                padding: 1rem;
                border-radius: 0.5rem;
                border: 2px solid {COLOR_SCHEMES.get(color, '#0066CC')};
                background-color: rgba(0, 102, 204, 0.05);
                text-align: center;
            ">
                <h3 style="margin: 0; color: {COLOR_SCHEMES.get(color, '#0066CC')};">
                    {item['title']}
                </h3>
                <h2 style="margin: 0.5rem 0; color: #333;">
                    {item['value']}
                </h2>
                <p style="margin: 0; color: {COLOR_SCHEMES.get(color, '#0066CC')};">
                    {item.get('change', '')}
                </p>
            </div>
            """, unsafe_allow_html=True)

# =====================================
# Filter Components
# =====================================

def date_range_filter(key: str = "date_filter", default_days: int = 30):
    """
    Create a date range filter widget
    
    Args:
        key: Unique key for the widget
        default_days: Default number of days to look back
    
    Returns:
        Tuple of (start_date, end_date)
    """
    col1, col2 = st.columns(2)
    
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now().date() - pd.Timedelta(days=default_days),
            key=f"{key}_start"
        )
    
    with col2:
        end_date = st.date_input(
            "End Date",
            value=datetime.now().date(),
            key=f"{key}_end"
        )
    
    return start_date, end_date

def multi_select_filter(options: List[str], label: str, key: str,
                       default_all: bool = True):
    """
    Create a multi-select filter with "Select All" functionality
    
    Args:
        options: List of available options
        label: Filter label
        key: Unique key for the widget
        default_all: Whether to select all options by default
    
    Returns:
        List of selected options
    """
    if default_all:
        default_selection = options
    else:
        default_selection = []
    
    selected = st.multiselect(
        label,
        options=options,
        default=default_selection,
        key=key
    )
    
    # Add select all/none buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button(f"Select All", key=f"{key}_all"):
            st.session_state[key] = options
            st.experimental_rerun()
    
    with col2:
        if st.button(f"Clear All", key=f"{key}_none"):
            st.session_state[key] = []
            st.experimental_rerun()
    
    return selected

def numeric_range_filter(min_val: float, max_val: float, label: str, 
                        key: str, step: float = 1.0):
    """
    Create a numeric range filter
    
    Args:
        min_val: Minimum value
        max_val: Maximum value
        label: Filter label
        key: Unique key for the widget
        step: Step size for the slider
    
    Returns:
        Tuple of (min_selected, max_selected)
    """
    return st.slider(
        label,
        min_value=min_val,
        max_value=max_val,
        value=(min_val, max_val),
        step=step,
        key=key
    )

# =====================================
# Layout Components
# =====================================

def two_column_layout(left_content_func, right_content_func, 
                     left_width: int = 1, right_width: int = 1):
    """
    Create a two-column layout with custom content functions
    
    Args:
        left_content_func: Function to render left column content
        right_content_func: Function to render right column content
        left_width: Relative width of left column
        right_width: Relative width of right column
    """
    col1, col2 = st.columns([left_width, right_width])
    
    with col1:
        left_content_func()
    
    with col2:
        right_content_func()

def tabbed_content(tab_config: Dict):
    """
    Create tabbed content layout
    
    Args:
        tab_config: Dictionary with tab names as keys and content functions as values
    
    Example:
        tab_config = {
            "📊 Overview": render_overview,
            "📈 Details": render_details
        }
    """
    tabs = st.tabs(list(tab_config.keys()))
    
    for i, (tab_name, content_func) in enumerate(tab_config.items()):
        with tabs[i]:
            content_func()

def expandable_section(title: str, content_func, expanded: bool = False,
                      help_text: str = None):
    """
    Create an expandable section with custom content
    
    Args:
        title: Section title
        content_func: Function to render section content
        expanded: Whether section should be expanded by default
        help_text: Optional help text
    """
    with st.expander(title, expanded=expanded, help=help_text):
        content_func()

# =====================================
# Utility Functions
# =====================================

def format_currency(value: float, currency: str = None) -> str:
    """Format currency values"""
    symbol = currency or NUMBER_FORMATS["currency_symbol"]
    return f"{symbol}{value:,.{NUMBER_FORMATS['decimal_places']}f}"

def format_percentage(value: float) -> str:
    """Format percentage values"""
    return f"{value:.{NUMBER_FORMATS['percentage_decimal_places']}f}%"

def format_large_number(value: float) -> str:
    """Format large numbers with K, M, B suffixes"""
    if value >= 1_000_000_000:
        return f"{value/1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value/1_000:.1f}K"
    else:
        return f"{value:.0f}"

def create_download_button(data: Any, filename: str, button_label: str,
                          file_format: str = "csv"):
    """
    Create a download button for various data formats
    
    Args:
        data: Data to download
        filename: Download filename
        button_label: Button text
        file_format: File format (csv, json, xlsx)
    """
    if file_format == "csv" and hasattr(data, 'to_csv'):
        file_data = data.to_csv(index=False)
        mime_type = "text/csv"
    elif file_format == "json":
        import json
        file_data = json.dumps(data, indent=2) if not isinstance(data, str) else data
        mime_type = "application/json"
    else:
        file_data = str(data)
        mime_type = "text/plain"
    
    st.download_button(
        label=button_label,
        data=file_data,
        file_name=filename,
        mime=mime_type
    )
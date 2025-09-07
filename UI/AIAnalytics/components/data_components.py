"""
Data display components
"""
import streamlit as st
import pandas as pd
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

def enhanced_dataframe(data: pd.DataFrame, title: str = None, 
                      max_rows: int = 100, searchable: bool = True,
                      downloadable: bool = True, **kwargs):
    """Display an enhanced dataframe with search and download capabilities"""
    if title:
        st.subheader(title)
    
    if searchable:
        # Add search functionality
        search_term = st.text_input("🔍 Search data:", key=f"search_{title}")
        if search_term:
            # Simple text search across all columns
            mask = data.astype(str).apply(
                lambda x: x.str.contains(search_term, case=False, na=False)
            ).any(axis=1)
            data = data[mask]
    
    # Display the dataframe
    st.dataframe(data.head(max_rows), use_container_width=True)
    
    if downloadable:
        # Add download button
        csv = data.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"{title or 'data'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

def date_range_filter(key: str, default_days: int = 30) -> tuple:
    """Create a date range filter widget"""
    col1, col2 = st.columns(2)
    
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=default_days),
            key=f"{key}_start"
        )
    
    with col2:
        end_date = st.date_input(
            "End Date", 
            value=datetime.now(),
            key=f"{key}_end"
        )
    
    return start_date, end_date

def data_summary_card(data: pd.DataFrame, title: str = "Data Summary"):
    """Display a summary card for the dataset"""
    with st.expander(f"📊 {title}", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", len(data))
        
        with col2:
            st.metric("Total Columns", len(data.columns))
        
        with col3:
            numeric_cols = data.select_dtypes(include=['number']).columns
            st.metric("Numeric Columns", len(numeric_cols))
        
        with col4:
            missing_data = data.isnull().sum().sum()
            st.metric("Missing Values", missing_data)

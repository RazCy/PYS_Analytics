"""
Navigation and sidebar components
"""
import streamlit as st
from config.settings import NAVIGATION_PAGES

def render_sidebar() -> str:
    """Render sidebar navigation and return selected page"""
    st.sidebar.title("🏢 AI Analytics Dashboard")
    st.sidebar.markdown("---")
    
    # Add app info
    with st.sidebar.expander("ℹ️ About"):
        st.write("""
        **AI Analytics Dashboard** helps vendors optimize their booking 
        business through data-driven insights and AI recommendations.
        
        Upload your booking data to get started with comprehensive 
        analytics including customer patterns, RFM analysis, churn 
        prediction, and actionable business recommendations.
        """)
    
    st.sidebar.markdown("---")
    
    # Navigation menu
    selected_page = st.sidebar.radio(
        "📍 Navigate to:", 
        NAVIGATION_PAGES,
        help="Select a page to analyze different aspects of your business"
    )
    
    # Add quick stats if data is available
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Quick Stats")
    
    # This could be populated with real-time data
    col1, col2 = st.sidebar.columns(2)
    with col1:
        st.metric("Status", "Active", help="System status")
    with col2:
        st.metric("Data", "Ready", help="Data availability")
    
    return selected_page

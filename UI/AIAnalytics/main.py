"""
AI Analytics Dashboard - Main Entry Point
=========================================

A comprehensive Streamlit application for AI-powered booking analytics.
This is the main entry point that orchestrates all components.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import core components
from config.settings import APP_CONFIG, load_custom_css
from api.client import APIClient
from app_pages import (
    upload, dashboard, patterns, rfm, 
    customer_recommendations, churn, enhanced_recommendations
)
from debug_utils import debug_panel



def setup_page_config():
    """Configure Streamlit page settings"""
    st.set_page_config(**APP_CONFIG)
   # hide_streamlit_style()
    load_custom_css()

def create_sidebar_navigation():
    """Create sidebar navigation menu"""
    st.sidebar.title("🏢 AI Analytics Dashboard")
    st.sidebar.markdown("---")
    
    # Application info
    st.sidebar.info("""
    **AI-Powered Analytics**
    Transform your booking data into actionable business insights.
    """)
    
    # Navigation menu
    pages = {
        "📁 Upload Data": upload,
        "📊 Dashboard": dashboard,
        "👥 Booking Patterns": patterns,
        "🎯 Customer Analysis": rfm,
        "🔮 Customer Recommendations": customer_recommendations,
        #"⚠️ Churn Analysis": churn,
        "🎯 Recommendations": enhanced_recommendations
    }
    
    return pages

def main():
    """Main application entry point"""
    try:
        # Setup page configuration
        setup_page_config()
        
        # Initialize API client
        api_client = APIClient()
        
        # Create navigation
        pages = create_sidebar_navigation()
        
        # Page selection
        selected_page = st.sidebar.radio(
            "Navigate to:",
            list(pages.keys()),
            help="Select a page to view different analytics insights"
        )
        
        # Add page status indicator
        with st.sidebar:
            st.markdown("---")
            st.markdown("**📊 Data Status**")
            
            # You can add data connectivity checks here
            try:
                # Quick health check
                health = api_client.health_check()
                if health:
                    st.success("✅ API Connected")
                else:
                    st.error("❌ API Offline")
            except:
                st.warning("⚠️ Connection Unknown")
            
            # Add debug panel
            st.markdown("---")
            debug_panel()
        
        # Render selected page
        try:
            page_module = pages[selected_page]
            page_module.render(api_client)
            
        except Exception as page_error:
            st.error(f"Error loading page: {str(page_error)}")
            st.info("Please try refreshing the page or contact support.")
            
    except Exception as main_error:
        st.error(f"Application Error: {str(main_error)}")
        st.info("Please check your configuration and try again.")

def run_dev_server():
    """Development server runner"""
    import subprocess
    import os
    
    # Set development environment variables
    os.environ["STREAMLIT_ENV"] = "development"
    
    # Run Streamlit
    subprocess.run([
        "streamlit", "run", __file__,
        "--server.port", "8501",
        "--server.address", "localhost",
        "--server.headless", "false"
    ])

if __name__ == "__main__":
    # Check if running in development mode
    if len(sys.argv) > 1 and sys.argv[1] == "--dev":
        run_dev_server()
    else:
        main()
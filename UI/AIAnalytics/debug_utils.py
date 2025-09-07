"""
Debug utilities for API client logging
Add this to your Streamlit app to enable debug logging
"""

import streamlit as st
from api.client import APIClient
import logging

def debug_panel():
    """Add a debug panel to your Streamlit app"""
    with st.expander("🔧 Debug Panel", expanded=False):
        st.subheader("API Client Debug Tools")
        
        # Initialize client
        client = APIClient()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Enable Debug Logging"):
                client.enable_debug_logging("INFO")
                st.success("Debug logging enabled!")
        
        with col2:
            if st.button("Enable Verbose Logging"):
                client.enable_debug_logging("DEBUG")
                st.success("Verbose logging enabled!")
        
        with col3:
            if st.button("Disable Debug Logging"):
                client.disable_debug_logging()
                st.success("Debug logging disabled!")
        
        # Show auth status
        st.subheader("Authentication Status")
        auth_status = client.get_auth_status()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Authenticated", "✅ Yes" if auth_status["is_authenticated"] else "❌ No")
            st.metric("Auth Enabled", "✅ Yes" if auth_status["auth_enabled"] else "❌ No")
            st.metric("Token Length", auth_status["token_length"])
        
        with col2:
            st.metric("Header Name", auth_status["header_name"])
            st.metric("Cookie Name", auth_status["cookie_name"])
            st.metric("Test Token", "✅ Configured" if auth_status["test_token_configured"] else "❌ Not Set")
        
        # Test API call
        st.subheader("Test API Call")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Test Health Check"):
                with st.spinner("Making API call with debug logging..."):
                    result = client.health_check()
                    if result:
                        st.success("API call successful!")
                        st.json(result)
                    else:
                        st.error("API call failed! Check the console/logs for details.")
        
        with col2:
            if st.button("Test Auth Variations"):
                with st.spinner("Testing different auth header formats..."):
                    results = client.test_auth_variations("/health")
                    st.write("Auth Test Results:")
                    for method, result in results.items():
                        if result:
                            st.success(f"✅ {method}: Success")
                        else:
                            st.error(f"❌ {method}: Failed")
        
        # Test upload endpoint specifically
        st.subheader("Upload Endpoint Test")
        if st.button("Test Upload Endpoint (No File)"):
            with st.spinner("Testing upload endpoint authentication..."):
                # Test with empty file to see if auth works
                import io
                empty_file = io.BytesIO(b"test,data\n1,2")
                empty_file.name = "test.csv"
                result = client.upload_csv(empty_file)
                if result:
                    st.success("Upload endpoint auth successful!")
                    st.json(result)
                else:
                    st.error("Upload endpoint auth failed! Check logs for details.")
        
        # Show current token (masked)
        if auth_status["is_authenticated"]:
            st.subheader("Current Token (Masked)")
            token = client.get_auth_token()
            if token:
                masked_token = token[:8] + "..." + token[-8:] if len(token) > 16 else "***"
                st.code(f"Token: {masked_token} (Length: {len(token)})")

def show_logs():
    """Display recent logs in the Streamlit app"""
    st.subheader("Recent Logs")
    
    # This is a simple way to show logs - in production you might want to use a proper log viewer
    st.info("Check your terminal/console for detailed API request logs. The logs will show:")
    st.markdown("""
    - 🚀 Request method and URL
    - 📋 Request headers (including X-Auth_token)
    - 📦 Request payload (JSON/data)
    - 🔍 Query parameters
    - ✅ Response status and headers
    - 📦 Response body
    - ⚠️ Any errors or warnings
    """)

if __name__ == "__main__":
    st.title("API Client Debug Tools")
    debug_panel()
    show_logs()

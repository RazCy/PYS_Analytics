import streamlit as st
import pandas as pd


def render(api_client):
    """Page for uploading CSV files"""
    st.header("📁 Upload Data")
    st.markdown("Upload your booking data CSV file to begin analysis")
    
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="Upload a CSV file containing booking data with columns like CustomerName, BookingStatus, etc."
    )
    
    if uploaded_file is not None:
        try:
            # Show file details
            st.success(f"File uploaded: {uploaded_file.name}")
            
            # Preview data
            df = pd.read_csv(uploaded_file)
            st.subheader("Data Preview")
            st.dataframe(df.head(10))
            
            st.subheader("Data Summary")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                st.metric("File Size", f"{len(df) * len(df.columns)} cells")
            
            # Upload to backend
            if st.button("Process Data", type="primary"):
                with st.spinner("Processing data..."):
                    uploaded_file.seek(0)  # Reset file pointer
                    result = api_client.upload_csv(uploaded_file)
                    if result:
                        st.success(f"✅ Data processed successfully! {result.get('rows', 0)} rows loaded.")
                        st.balloons()
                    else:
                        st.error("❌ Failed to process data. Please check your file format.")
                        
        except Exception as e:
            st.error(f"Error reading file: {str(e)}")
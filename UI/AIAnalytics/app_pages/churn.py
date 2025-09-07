import streamlit as st
import pandas as pd


def render(api_client):
    """Page for customer churn risk analysis"""
    st.header("⚠️ Churn Risk Analysis")
    
    churn_data = api_client.get_churn_analysis()
    if not churn_data:
        st.warning("No churn analysis data available.")
        return
    
    # Churn risk summary
    st.subheader("Churn Risk Overview")
    if 'risk_summary' in churn_data:
        summary = churn_data['risk_summary']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="risk-high">', unsafe_allow_html=True)
            st.metric("High Risk", summary.get('high_risk', 0))
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="risk-medium">', unsafe_allow_html=True)
            st.metric("Medium Risk", summary.get('medium_risk', 0))
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="risk-low">', unsafe_allow_html=True)
            st.metric("Low Risk", summary.get('low_risk', 0))
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Individual customer risk scores
    if 'customer_risks' in churn_data:
        st.subheader("Customer Risk Scores")
        risk_df = pd.DataFrame(churn_data['customer_risks'])
        
        # Color code by risk level
        def color_risk(val):
            if val >= 0.7:
                return 'background-color: #ffcdd2'
            elif val >= 0.4:
                return 'background-color: #fff3e0'
            else:
                return 'background-color: #c8e6c9'
        
        if 'churn_probability' in risk_df.columns:
            styled_df = risk_df.style.applymap(
                color_risk, 
                subset=['churn_probability']
            )
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.dataframe(risk_df, use_container_width=True)
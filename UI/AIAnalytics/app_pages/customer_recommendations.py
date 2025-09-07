import streamlit as st
import pandas as pd

def render(api_client):
    """UI for displaying customer recommendations and summary insights."""
    st.header("🤝 Customer Recommendations & Booking Insights")

    # Trigger the recommendation analysis
    if st.button("Analyze Customer Bookings"):
        with st.spinner("Analyzing booking data..."):
            # Call your API method - replace this with your API client call as appropriate
            results = api_client.get_all_customers_for_recommendations()

        if not results or not results['individual_recommendations']:
            st.error("No recommendations available or analysis failed.")
            return

        # Show total customers analyzed
        st.metric("Total Customers Analyzed", results['total_customers_analyzed'])

        # Display summary insights (strategic, actionable text)
        st.subheader("📊 Strategic Summary Insights")
        st.info(results['summary_insights'])

        # Option to show individual customer recommendations
        st.subheader("🔎 Browse Individual Customer Recommendations")
        customer_names = sorted(results['individual_recommendations'].keys())
        selected_customer = st.selectbox("Select Customer", customer_names)
        recs = results['individual_recommendations'][selected_customer]

        # Display recommendations for selected customer
        st.write(f"**Recommendations for {selected_customer}:**")
        if isinstance(recs, dict):
            for key, value in recs.items():
                st.write(f"- **{key}**: {value}")
        elif isinstance(recs, list):
            for item in recs:
                st.write(f"- {item}")
        else:
            st.write(recs)

        # (Optional) Download option for all recommendations
        st.download_button(
            label="Download All Recommendations (CSV)",
            data=pd.DataFrame(results['individual_recommendations']).to_csv(),
            file_name='customer_recommendations.csv',
            mime='text/csv'
        )

# Usage example:
# render_customer_recommendations(api_client)

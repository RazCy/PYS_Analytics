import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta


def render(api_client):
    """Page for various ML predictions"""
    st.header("🔮 Predictions & Forecasting")

    # Prediction type selector
    prediction_type = st.selectbox(
        "Select Prediction Type",
        ["cancellation", "repeat_booking", "churn", "booking_volume"]
    )

    if prediction_type == "booking_volume":
        days = st.slider("Forecast Days", 7, 90, 30)
        predictions = api_client.get_predictions(prediction_type, days=days)
    else:
        predictions = api_client.get_predictions(prediction_type)

    if not predictions:
        st.warning("No prediction data available.")
        return

    if prediction_type == "booking_volume":
        st.subheader(f"Booking Volume Forecast ({days} days)")
        if 'predictions' in predictions:
            pred_data = predictions['predictions']
            dates = [datetime.now() + timedelta(days=i) for i in range(len(pred_data))]
            
            fig = px.line(
                x=dates,
                y=pred_data,
                title="Booking Volume Forecast",
                labels={'x': 'Date', 'y': 'Predicted Bookings'}
            )
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.subheader(f"{prediction_type.replace('_', ' ').title()} Predictions")
        
        # Display predictions in a table
        if 'predictions' in predictions:
            pred_df = pd.DataFrame(predictions['predictions'])
            st.dataframe(pred_df, use_container_width=True)
        
        # Show model accuracy if available
        if 'model_accuracy' in predictions:
            st.metric(
                "Model Accuracy",
                f"{predictions['model_accuracy']:.2%}"
            )
  
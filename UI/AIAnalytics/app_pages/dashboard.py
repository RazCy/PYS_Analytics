"""
Dashboard Page Module
====================

Main dashboard page displaying key business metrics and insights.
This demonstrates the new modular structure with reusable components.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from components import (
    kpi_row, business_insight_card, create_line_chart, 
    create_bar_chart, create_pie_chart, enhanced_dataframe, date_range_filter
)
from utils.formatting import format_currency, format_percentage, format_number
from utils.helpers import safe_divide, calculate_growth_rate

def render(api_client):
    """
    Render the dashboard page
    
    Args:
        api_client: API client instance for data fetching
    """
    st.header("📊 Business Dashboard")
    st.markdown("*Real-time insights into your booking performance*")
    
    # Add date filter
    st.subheader("📅 Time Period")
    start_date, end_date = date_range_filter("dashboard_filter", default_days=30)
    
    # Load dashboard data
    with st.spinner("Loading dashboard data..."):
        dashboard_data = api_client.get_dashboard_data()

    if not dashboard_data:
        st.error("❌ Failed to load dashboard data. Please check your connection.")
        return
    
    # Render main sections
    _render_kpi_section(dashboard_data)
    st.divider()
    _render_trend_analysis(dashboard_data)
    st.divider()
    _render_business_insights(dashboard_data)
    st.divider()
    _render_recent_activity(dashboard_data, api_client)

def _render_kpi_section(dashboard_data: dict):
    """Render the KPI metrics section"""
    st.subheader("📈 Key Performance Indicators")
    
    # Use the actual API response structure
    metrics = [
        {
            "title": "Total Bookings",
            "value": format_number(dashboard_data.get('total_bookings', 0)),
            "delta": None,
            "help_text": "Total number of bookings in selected period"
        },
        {
            "title": "Total Revenue",
            "value": format_currency(dashboard_data.get('total_revenue', 0)),
            "delta": None,
            "help_text": "Total revenue generated"
        },
        {
            "title": "Avg Booking Value",
            "value": format_currency(dashboard_data.get('avg_booking_value', 0)),
            "delta": None,
            "help_text": "Average revenue per booking"
        },
        {
            "title": "Cancellation Rate",
            "value": format_percentage(dashboard_data.get('cancellation_rate', 0)),
            "delta": None,
            "delta_color": "inverse",
            "help_text": "Percentage of cancelled bookings"
        },
        {
            "title": "Repeat Customer Rate",
            "value": format_percentage(dashboard_data.get('repeat_customer_rate', 0)),
            "delta": None,
            "help_text": "Percentage of returning customers"
        }
    ]
    
    kpi_row(metrics)

def _render_trend_analysis(dashboard_data: dict):
    """Render trend analysis charts"""
    st.subheader("📈 Trend Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue overview chart
        revenue_data = {
            'Metric': ['Total Revenue', 'Avg Booking Value', 'Total Bookings'],
            'Value': [
                dashboard_data.get('total_revenue', 0), 
                dashboard_data.get('avg_booking_value', 0), 
                dashboard_data.get('total_bookings', 0)
            ]
        }
        
        revenue_df = pd.DataFrame(revenue_data)
        
        fig = create_bar_chart(
            revenue_df, 
            "Metric", 
            "Value", 
            "Revenue & Booking Metrics",
            color_scale='Viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Customer metrics pie chart
        customer_data = {
            'Metric': ['Repeat Customers', 'New Customers', 'Cancelled Bookings'],
            'Value': [
                dashboard_data.get('repeat_customer_rate', 0), 
                100 - dashboard_data.get('repeat_customer_rate', 0), 
                dashboard_data.get('cancellation_rate', 0)
            ]
        }
        
        customer_df = pd.DataFrame(customer_data)
        
        fig = create_pie_chart(
            customer_df,
            "Value",
            "Metric", 
            "Customer Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

def _render_business_insights(dashboard_data: dict):
    """Render business insights section"""
    st.subheader("💡 Business Insights")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Total customers insight
        total_customers = dashboard_data.get('total_customers', 0)
        business_insight_card(
            "Customer Base",
            f"You have {total_customers} customers in your database",
            "info",
            "👥"
        )
    
    with col2:
        # Repeat customer rate insight
        repeat_rate = dashboard_data.get('repeat_customer_rate', 0)
        if repeat_rate >= 80:
            insight_type = "success"
            insight_icon = "🎉"
            insight_message = f"Excellent customer retention at {repeat_rate:.1f}%"
        elif repeat_rate >= 60:
            insight_type = "info"
            insight_icon = "👍"
            insight_message = f"Good customer retention at {repeat_rate:.1f}%"
        else:
            insight_type = "warning"
            insight_icon = "⚠️"
            insight_message = f"Consider improving retention - current rate: {repeat_rate:.1f}%"
        
        business_insight_card(
            "Customer Retention",
            insight_message,
            insight_type,
            insight_icon
        )
    
    with col3:
        # Revenue efficiency insight
        total_revenue = dashboard_data.get('total_revenue', 0)
        total_bookings = dashboard_data.get('total_bookings', 1)
        avg_revenue = safe_divide(total_revenue, total_bookings, 0)
        
        if avg_revenue > 200:
            insight_type = "success"
            insight_icon = "💰"
            insight_message = f"Excellent average booking value of {format_currency(avg_revenue)}"
        elif avg_revenue > 100:
            insight_type = "info"
            insight_icon = "💡"
            insight_message = f"Good average booking value of {format_currency(avg_revenue)}"
        else:
            insight_type = "warning"
            insight_icon = "⚠️"
            insight_message = f"Consider value optimization - current average: {format_currency(avg_revenue)}"
        
        business_insight_card(
            "Revenue Efficiency",
            insight_message,
            insight_type,
            insight_icon
        )

def _render_recent_activity(dashboard_data: dict, api_client):
    """Render recent activity section"""
    st.subheader("📋 Activity Summary")
    
    # Display key metrics in a summary format
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Total Bookings",
            dashboard_data.get('total_bookings', 0),
            help="Total number of bookings"
        )
    
    with col2:
        st.metric(
            "Total Revenue",
            format_currency(dashboard_data.get('total_revenue', 0)),
            help="Total revenue generated"
        )
    
    with col3:
        st.metric(
            "Total Customers",
            dashboard_data.get('total_customers', 0),
            help="Number of unique customers"
        )
    
    # Additional metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Avg Lead Days",
            f"{dashboard_data.get('avg_lead_days', 0):.1f}",
            help="Average days between booking and service"
        )
    
    with col2:
        st.metric(
            "Cancellation Rate",
            f"{dashboard_data.get('cancellation_rate', 0):.1f}%",
            help="Percentage of cancelled bookings"
        )
    
    with col3:
        st.metric(
            "Repeat Rate",
            f"{dashboard_data.get('repeat_customer_rate', 0):.1f}%",
            help="Percentage of returning customers"
        )

def _render_quick_actions(api_client):
    """Render quick action buttons"""
    st.subheader("⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔄 Refresh Data", use_container_width=True):
            # Clear cache and refresh
            api_client.clear_cache()
            st.experimental_rerun()
    
    with col2:
        if st.button("📊 Generate Report", use_container_width=True):
            with st.spinner("Generating report..."):
                report = api_client.generate_report("dashboard_summary")
                if report:
                    st.success("Report generated successfully!")
                    # You could add download functionality here
    
    with col3:
        if st.button("📧 Send Summary", use_container_width=True):
            st.info("Email summary feature coming soon!")
    
    with col4:
        if st.button("⚙️ Settings", use_container_width=True):
            st.info("Settings panel coming soon!")

# Additional utility functions specific to dashboard
def _calculate_trend_direction(current_value: float, previous_value: float) -> str:
    """Calculate trend direction emoji"""
    if current_value > previous_value:
        return "📈"
    elif current_value < previous_value:
        return "📉"
    else:
        return "➡️"

def _get_performance_status(metric_value: float, threshold_good: float, 
                           threshold_poor: float) -> tuple:
    """Get performance status and color"""
    if metric_value >= threshold_good:
        return "Excellent", "success"
    elif metric_value >= threshold_poor:
        return "Good", "info"
    else:
        return "Needs Attention", "warning"
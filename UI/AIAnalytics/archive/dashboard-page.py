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
    create_bar_chart, enhanced_dataframe, date_range_filter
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
        dashboard_data = api_client.get_dashboard_data({
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        })
    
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
    
    kpis = dashboard_data.get('kpis', {})
    
    # Prepare KPI metrics with proper formatting
    metrics = [
        {
            "title": "Total Bookings",
            "value": format_number(kpis.get('total_bookings', 0)),
            "delta": f"+{kpis.get('bookings_growth', 0):.1f}%" if kpis.get('bookings_growth', 0) > 0 else f"{kpis.get('bookings_growth', 0):.1f}%",
            "help_text": "Total number of bookings in selected period"
        },
        {
            "title": "Total Revenue",
            "value": format_currency(kpis.get('total_revenue', 0)),
            "delta": f"+{kpis.get('revenue_growth', 0):.1f}%" if kpis.get('revenue_growth', 0) > 0 else f"{kpis.get('revenue_growth', 0):.1f}%",
            "help_text": "Total revenue generated"
        },
        {
            "title": "Avg Booking Value",
            "value": format_currency(safe_divide(kpis.get('total_revenue', 0), kpis.get('total_bookings', 1))),
            "delta": f"+{kpis.get('avg_value_growth', 0):.1f}%" if kpis.get('avg_value_growth', 0) > 0 else f"{kpis.get('avg_value_growth', 0):.1f}%",
            "help_text": "Average revenue per booking"
        },
        {
            "title": "Cancellation Rate",
            "value": format_percentage(kpis.get('cancellation_rate', 0)),
            "delta": f"{kpis.get('cancellation_change', 0):+.1f}%",
            "delta_color": "inverse",
            "help_text": "Percentage of cancelled bookings"
        },
        {
            "title": "Repeat Customer Rate",
            "value": format_percentage(kpis.get('repeat_customer_rate', 0)),
            "delta": f"{kpis.get('repeat_rate_change', 0):+.1f}%",
            "help_text": "Percentage of returning customers"
        }
    ]
    
    kpi_row(metrics)

def _render_trend_analysis(dashboard_data: dict):
    """Render trend analysis charts"""
    st.subheader("📈 Trend Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly booking trend
        monthly_data = dashboard_data.get('monthly_trend', {})
        if monthly_data:
            trend_df = pd.DataFrame([
                {"Month": month, "Bookings": bookings}
                for month, bookings in monthly_data.items()
            ])
            
            fig = create_line_chart(
                trend_df, 
                "Month", 
                "Bookings", 
                "Monthly Booking Trend"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No monthly trend data available")
    
    with col2:
        # Service popularity
        service_data = dashboard_data.get('top_activities', {})
        if service_data:
            service_df = pd.DataFrame([
                {"Service": service, "Bookings": count}
                for service, count in service_data.items()
            ])
            
            fig = create_bar_chart(
                service_df,
                "Service",
                "Bookings", 
                "Most Popular Services",
                orientation='h',
                color_scale='Viridis'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No service data available")

def _render_business_insights(dashboard_data: dict):
    """Render business insights section"""
    st.subheader("💡 Business Insights")
    
    kpis = dashboard_data.get('kpis', {})
    monthly_trend = dashboard_data.get('monthly_trend', {})
    activities = dashboard_data.get('top_activities', {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Peak month insight
        if monthly_trend:
            peak_month = max(monthly_trend, key=monthly_trend.get)
            peak_bookings = monthly_trend[peak_month]
            business_insight_card(
                "Peak Performance",
                f"{peak_month} was your best month with {peak_bookings} bookings",
                "success",
                "📈"
            )
    
    with col2:
        # Most popular service insight
        if activities:
            most_popular = max(activities, key=activities.get)
            popularity_count = activities[most_popular]
            total_bookings = sum(activities.values())
            popularity_percentage = (popularity_count / total_bookings) * 100
            
            business_insight_card(
                "Service Leader",
                f"{most_popular} accounts for {popularity_percentage:.1f}% of all bookings",
                "info",
                "🏆"
            )
    
    with col3:
        # Revenue efficiency insight
        total_revenue = kpis.get('total_revenue', 0)
        total_bookings = kpis.get('total_bookings', 1)
        avg_revenue = total_revenue / total_bookings
        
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
    st.subheader("📋 Recent Activity Summary")
    
    # Try to get recent bookings data
    recent_data = dashboard_data.get('recent_bookings', [])
    
    if recent_data:
        # Convert to DataFrame for display
        recent_df = pd.DataFrame(recent_data)
        
        # Format columns for better display
        if 'booking_date' in recent_df.columns:
            recent_df['booking_date'] = pd.to_datetime(recent_df['booking_date']).dt.strftime('%Y-%m-%d')
        
        if 'booking_value' in recent_df.columns:
            recent_df['booking_value'] = recent_df['booking_value'].apply(lambda x: format_currency(x) if pd.notna(x) else 'N/A')
        
        enhanced_dataframe(
            recent_df.head(20),
            title="Recent Bookings",
            max_rows=20,
            searchable=True,
            downloadable=True
        )
    else:
        st.info("No recent activity data available")
    
    # Activity summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        bookings_today = dashboard_data.get('bookings_today', 0)
        st.metric(
            "Today's Bookings",
            bookings_today,
            help="Number of bookings made today"
        )
    
    with col2:
        revenue_today = dashboard_data.get('revenue_today', 0)
        st.metric(
            "Today's Revenue",
            format_currency(revenue_today),
            help="Revenue generated today"
        )
    
    with col3:
        pending_bookings = dashboard_data.get('pending_bookings', 0)
        st.metric(
            "Pending Confirmations",
            pending_bookings,
            help="Bookings awaiting confirmation"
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
"""
Reusable metric and KPI components
"""
import streamlit as st
from typing import List, Dict, Optional, Union

def metric_card(title: str, value: Union[str, int, float], 
                delta: Optional[str] = None, 
                delta_color: str = "normal",
                help_text: Optional[str] = None):
    """Create a styled metric card"""
    st.metric(
        label=title,
        value=value,
        delta=delta,
        delta_color=delta_color,
        help=help_text
    )

def kpi_row(metrics: List[Dict]):
    """Create a row of KPI metrics"""
    if not metrics:
        return
    
    cols = st.columns(len(metrics))
    for i, metric in enumerate(metrics):
        with cols[i]:
            metric_card(**metric)

def business_summary_cards(summary_data: Dict):
    """Create business summary cards"""
    st.subheader("📊 Business Summary")
    
    # Define standard metrics
    standard_metrics = [
        {
            "title": "Total Bookings",
            "value": f"{summary_data.get('total_bookings', 0):,}",
            "help_text": "Total number of bookings in the period"
        },
        {
            "title": "Total Revenue", 
            "value": f"₹{summary_data.get('total_revenue', 0):,.0f}",
            "help_text": "Total revenue generated"
        },
        {
            "title": "Avg Booking Value",
            "value": f"₹{summary_data.get('avg_booking_value', 0):.0f}", 
            "help_text": "Average value per booking"
        },
        {
            "title": "Cancellation Rate",
            "value": f"{summary_data.get('cancellation_rate', 0):.1f}%",
            "delta_color": "inverse",
            "help_text": "Percentage of bookings cancelled"
        }
    ]
    
    kpi_row(standard_metrics)

def insight_card(title: str, message: str, card_type: str = "info", icon: str = "💡"):
    """Create business insight card"""
    card_functions = {
        "info": st.info,
        "success": st.success, 
        "warning": st.warning,
        "error": st.error
    }
    
    card_func = card_functions.get(card_type, st.info)
    card_func(f"{icon} **{title}**: {message}")

def business_insight_card(title: str, message: str, card_type: str = "info", icon: str = "💡"):
    """Create business insight card (alias for insight_card)"""
    insight_card(title, message, card_type, icon)

def priority_alert(message: str, priority: str = "high"):
    """Create priority-based alerts"""
    if priority == "critical":
        st.error(f"🚨 **CRITICAL**: {message}")
    elif priority == "high":
        st.warning(f"⚠️ **HIGH PRIORITY**: {message}")
    elif priority == "medium":
        st.info(f"ℹ️ **MEDIUM**: {message}")
    else:
        st.success(f"✅ **LOW**: {message}")

"""
Data formatting and utility functions
"""
import pandas as pd
from datetime import datetime
from typing import List, Dict, Union

def format_currency(amount: Union[int, float], currency: str = "₹") -> str:
    """Format currency values"""
    if pd.isna(amount):
        return f"{currency}0"
    return f"{currency}{amount:,.2f}"

def format_percentage(value: Union[int, float], decimals: int = 1) -> str:
    """Format percentage values"""
    if pd.isna(value):
        return "0.0%"
    return f"{value:.{decimals}f}%"

def format_number(value: Union[int, float], decimals: int = 0) -> str:
    """Format numeric values with commas"""
    if pd.isna(value):
        return "0"
    if decimals == 0:
        return f"{value:,.0f}"
    return f"{value:,.{decimals}f}"

def format_time_ago(days: int) -> str:
    """Format days into human-readable time"""
    if days == 0:
        return "Today"
    elif days == 1:
        return "Yesterday"  
    elif days < 7:
        return f"{days} days ago"
    elif days < 30:
        weeks = days // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} ago"
    else:
        months = days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"

def format_business_hours(hour_list: List[int]) -> List[str]:
    """Convert 24-hour format to business-friendly format"""
    time_labels = {
        0: "12:00-1:00 AM (Midnight)", 1: "1:00-2:00 AM (Early Morning)",
        2: "2:00-3:00 AM (Early Morning)", 3: "3:00-4:00 AM (Early Morning)", 
        4: "4:00-5:00 AM (Early Morning)", 5: "5:00-6:00 AM (Dawn)",
        6: "6:00-7:00 AM (Early Morning)", 7: "7:00-8:00 AM (Morning)",
        8: "8:00-9:00 AM (Morning)", 9: "9:00-10:00 AM (Morning)",
        10: "10:00-11:00 AM (Late Morning)", 11: "11:00 AM-12:00 PM (Late Morning)",
        12: "12:00-1:00 PM (Lunch)", 13: "1:00-2:00 PM (Afternoon)",
        14: "2:00-3:00 PM (Afternoon)", 15: "3:00-4:00 PM (Afternoon)",
        16: "4:00-5:00 PM (Late Afternoon)", 17: "5:00-6:00 PM (Evening)",
        18: "6:00-7:00 PM (Evening)", 19: "7:00-8:00 PM (Evening)",
        20: "8:00-9:00 PM (Evening)", 21: "9:00-10:00 PM (Night)",
        22: "10:00-11:00 PM (Night)", 23: "11:00 PM-12:00 AM (Late Night)"
    }
    return [time_labels.get(hour, f"{hour}:00-{hour+1}:00") for hour in sorted(hour_list)]

def categorize_time_periods(hour_list: List[int]) -> List[Dict]:
    """Group hours into business time periods"""
    periods = {
        'Early Morning': [0, 1, 2, 3, 4, 5],
        'Morning': [6, 7, 8, 9], 
        'Late Morning': [10, 11],
        'Afternoon': [12, 13, 14, 15, 16],
        'Evening': [17, 18, 19, 20],
        'Night': [21, 22, 23]
    }
    
    affected_periods = []
    for period, hours in periods.items():
        period_hours = [h for h in hour_list if h in hours]
        if period_hours:
            affected_periods.append({
                'period': period,
                'hours': period_hours,
                'count': len(period_hours),
                'readable_hours': [f"{h}:00" for h in period_hours]
            })
    
    return affected_periods

def safe_divide(numerator: Union[int, float], denominator: Union[int, float], 
                default: Union[int, float] = 0) -> float:
    """Safely divide two numbers, return default if division by zero"""
    if denominator == 0 or pd.isna(denominator) or pd.isna(numerator):
        return default
    return numerator / denominator

def extract_insights_from_data(data: Dict) -> List[Dict]:
    """Extract business insights from data patterns"""
    insights = []
    
    # Example insight extraction logic
    if 'hourly_bookings' in data:
        hourly = data['hourly_bookings']
        if hourly:
            peak_hour = max(hourly, key=hourly.get)
            peak_bookings = hourly[peak_hour]
            total_bookings = sum(hourly.values())
            peak_percentage = (peak_bookings / total_bookings) * 100
            
            if peak_percentage > 40:
                insights.append({
                    "title": "High Peak Hour Concentration",
                    "message": f"Peak hour ({peak_hour}:00) accounts for {peak_percentage:.1f}% of bookings. Consider dynamic pricing.",
                    "card_type": "warning",
                    "icon": "⏰"
                })
    
    return insights

"""
Helper Utilities
===============

Common helper functions for calculations, data processing, and business logic.
These utilities support the main application functionality.
"""

import pandas as pd
import numpy as np
from typing import Union, List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from config.settings import ACTIVITY_CONFIG 
def safe_divide(numerator: Union[int, float], denominator: Union[int, float], 
                default: Union[int, float] = 0) -> float:
    """
    Safely divide two numbers, handling division by zero
    
    Args:
        numerator: Number to divide
        denominator: Number to divide by
        default: Value to return if denominator is zero
    
    Returns:
        Division result or default value
    
    Examples:
        safe_divide(10, 2) -> 5.0
        safe_divide(10, 0) -> 0
        safe_divide(10, 0, -1) -> -1
    """
    if denominator == 0 or pd.isna(denominator) or pd.isna(numerator):
        return default
    return numerator / denominator

def calculate_growth_rate(current_value: Union[int, float], 
                         previous_value: Union[int, float]) -> float:
    """
    Calculate growth rate as a percentage
    
    Args:
        current_value: Current period value
        previous_value: Previous period value
    
    Returns:
        Growth rate as percentage (e.g., 0.15 for 15% growth)
    
    Examples:
        calculate_growth_rate(110, 100) -> 0.10 (10% growth)
        calculate_growth_rate(90, 100) -> -0.10 (10% decline)
    """
    if pd.isna(current_value) or pd.isna(previous_value) or previous_value == 0:
        return 0.0
    
    return (current_value - previous_value) / previous_value

def calculate_percentage_of_total(value: Union[int, float], 
                                 total: Union[int, float]) -> float:
    """
    Calculate what percentage a value is of the total
    
    Args:
        value: Individual value
        total: Total value
    
    Returns:
        Percentage as decimal (e.g., 0.25 for 25%)
    """
    return safe_divide(value, total, 0.0)

def moving_average(data: List[Union[int, float]], window_size: int = 3) -> List[float]:
    """
    Calculate moving average of a data series
    
    Args:
        data: List of numeric values
        window_size: Size of the moving window
    
    Returns:
        List of moving averages
    
    Examples:
        moving_average([1, 2, 3, 4, 5], 3) -> [2.0, 3.0, 4.0]
    """
    if len(data) < window_size:
        return []
    
    averages = []
    for i in range(window_size - 1, len(data)):
        window_data = data[i - window_size + 1:i + 1]
        avg = sum(window_data) / window_size
        averages.append(avg)
    
    return averages

def calculate_percentile(data: List[Union[int, float]], percentile: float) -> float:
    """
    Calculate percentile of a dataset
    
    Args:
        data: List of numeric values
        percentile: Percentile to calculate (0-100)
    
    Returns:
        Percentile value
    
    Examples:
        calculate_percentile([1, 2, 3, 4, 5], 50) -> 3.0 (median)
    """
    if not data:
        return 0.0
    
    return np.percentile(data, percentile)

def categorize_time_periods(hour_list: List[int]) -> Dict[str, List[int]]:
    """
    Group hours into business-relevant time periods
    
    Args:
        hour_list: List of hours in 24-hour format
    
    Returns:
        Dictionary mapping time periods to hour lists
    
    Examples:
        categorize_time_periods([6, 7, 14, 15]) -> 
        {'Morning': [6, 7], 'Afternoon': [14, 15]}
    """
    periods = {
        'Early Morning': [0, 1, 2, 3, 4, 5],
        'Morning': [6, 7, 8, 9],
        'Late Morning': [10, 11],
        'Lunch Time': [12, 13],
        'Afternoon': [14, 15, 16],
        'Evening': [17, 18, 19, 20],
        'Night': [21, 22, 23]
    }
    
    affected_periods = {}
    for period, hours in periods.items():
        period_hours = [h for h in hour_list if h in hours]
        if period_hours:
            affected_periods[period] = period_hours
    
    return affected_periods

def detect_outliers(data: List[Union[int, float]], method: str = 'iqr') -> List[bool]:
    """
    Detect outliers in a dataset
    
    Args:
        data: List of numeric values
        method: Method to use ('iqr' or 'zscore')
    
    Returns:
        List of boolean values indicating outliers
    """
    if not data or len(data) < 4:
        return [False] * len(data)
    
    data_array = np.array(data)
    
    if method == 'iqr':
        Q1 = np.percentile(data_array, 25)
        Q3 = np.percentile(data_array, 75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return [(x < lower_bound or x > upper_bound) for x in data]
    
    elif method == 'zscore':
        mean = np.mean(data_array)
        std = np.std(data_array)
        if std == 0:
            return [False] * len(data)
        z_scores = [(x - mean) / std for x in data]
        return [abs(z) > 2 for z in z_scores]
    
    return [False] * len(data)

def business_days_between(start_date: datetime, end_date: datetime) -> int:
    """
    Calculate number of business days between two dates
    
    Args:
        start_date: Start date
        end_date: End date
    
    Returns:
        Number of business days
    """
    return np.busday_count(start_date.date(), end_date.date())

def get_week_number(date_value: datetime) -> int:
    """
    Get week number of the year for a given date
    
    Args:
        date_value: Date to get week number for
    
    Returns:
        Week number (1-53)
    """
    return date_value.isocalendar()[1]

def get_quarter(date_value: datetime) -> int:
    """
    Get quarter number for a given date
    
    Args:
        date_value: Date to get quarter for
    
    Returns:
        Quarter number (1-4)
    """
    return (date_value.month - 1) // 3 + 1

def calculate_booking_frequency(booking_dates: List[datetime]) -> str:
    """
    Calculate booking frequency category based on booking history
    
    Args:
        booking_dates: List of booking dates
    
    Returns:
        Frequency category string
    """
    if len(booking_dates) < 2:
        return "New Customer"
    
    # Sort dates and calculate intervals
    sorted_dates = sorted(booking_dates)
    intervals = [(sorted_dates[i] - sorted_dates[i-1]).days 
                for i in range(1, len(sorted_dates))]
    
    avg_interval = sum(intervals) / len(intervals)
    
    if avg_interval <= 7:
        return "Weekly"
    elif avg_interval <= 30:
        return "Monthly"
    elif avg_interval <= 90:
        return "Quarterly"
    else:
        return "Occasional"

def determine_customer_segment(total_spent: float, total_bookings: int, 
                              days_since_last: int) -> str:
    """
    Determine customer segment based on business metrics
    
    Args:
        total_spent: Total amount customer has spent
        total_bookings: Total number of bookings
        days_since_last: Days since last booking
    
    Returns:
        Customer segment string
    """
    if total_spent >= 1000 and total_bookings >= 20:
        return "VIP Champion" if days_since_last <= 30 else "VIP At Risk"
    elif total_spent >= 500 and total_bookings >= 10:
        return "Loyal Customer" if days_since_last <= 60 else "Loyal At Risk"
    elif total_bookings >= 5:
        return "Regular Customer" if days_since_last <= 45 else "Regular At Risk"
    elif days_since_last <= 7:
        return "New Customer"
    else:
        return "Occasional Customer"

def calculate_clv(booking_values: List[float], booking_dates: List[datetime]) -> float:
    """
    Calculate Customer Lifetime Value
    
    Args:
        booking_values: List of booking amounts
        booking_dates: List of booking dates
    
    Returns:
        Estimated customer lifetime value
    """
    if not booking_values or not booking_dates:
        return 0.0
    
    total_spent = sum(booking_values)
    
    if len(booking_dates) < 2:
        return total_spent
    
    # Calculate booking span in days
    sorted_dates = sorted(booking_dates)
    booking_span_days = (sorted_dates[-1] - sorted_dates[0]).days
    
    if booking_span_days <= 0:
        return total_spent
    
    # Extrapolate to annual value
    annual_value = (total_spent / booking_span_days) * 365
    
    # Cap unrealistic projections
    return min(annual_value, total_spent * 3)

def normalize_data(data: List[Union[int, float]], 
                  method: str = 'min_max') -> List[float]:
    """
    Normalize data using specified method
    
    Args:
        data: List of numeric values
        method: Normalization method ('min_max' or 'z_score')
    
    Returns:
        List of normalized values
    """
    if not data:
        return []
    
    data_array = np.array(data)
    
    if method == 'min_max':
        min_val = np.min(data_array)
        max_val = np.max(data_array)
        if max_val == min_val:
            return [0.5] * len(data)  # All values are the same
        return [(x - min_val) / (max_val - min_val) for x in data]
    
    elif method == 'z_score':
        mean = np.mean(data_array)
        std = np.std(data_array)
        if std == 0:
            return [0.0] * len(data)  # All values are the same
        return [(x - mean) / std for x in data]
    
    return data

def aggregate_by_period(data: pd.DataFrame, date_column: str, 
                       value_column: str, period: str = 'month') -> Dict:
    """
    Aggregate data by time period
    
    Args:
        data: DataFrame with data
        date_column: Name of date column
        value_column: Name of value column to aggregate
        period: Time period ('day', 'week', 'month', 'quarter', 'year')
    
    Returns:
        Dictionary with period keys and aggregated values
    """
    if data.empty or date_column not in data.columns or value_column not in data.columns:
        return {}
    
    # Ensure date column is datetime
    data[date_column] = pd.to_datetime(data[date_column])
    
    # Group by period
    if period == 'day':
        grouped = data.groupby(data[date_column].dt.date)[value_column].sum()
    elif period == 'week':
        grouped = data.groupby(data[date_column].dt.to_period('W'))[value_column].sum()
    elif period == 'month':
        grouped = data.groupby(data[date_column].dt.to_period('M'))[value_column].sum()
    elif period == 'quarter':
        grouped = data.groupby(data[date_column].dt.to_period('Q'))[value_column].sum()
    elif period == 'year':
        grouped = data.groupby(data[date_column].dt.to_period('Y'))[value_column].sum()
    else:
        return {}
    
    return grouped.to_dict()

def validate_email(email: str) -> bool:
    """
    Validate email address format
    
    Args:
        email: Email address to validate
    
    Returns:
        True if valid, False otherwise
    """
    import re
    
    if not email or pd.isna(email):
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, str(email)))

def validate_phone(phone: str) -> bool:
    """
    Validate phone number format (Indian mobile numbers)
    
    Args:
        phone: Phone number to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not phone or pd.isna(phone):
        return False
    
    # Remove any non-digit characters
    digits_only = ''.join(filter(str.isdigit, str(phone)))
    
    # Indian mobile numbers: 10 digits or 11 digits starting with 0
    return (len(digits_only) == 10 or 
            (len(digits_only) == 11 and digits_only.startswith('0')))

def clean_text(text: str) -> str:
    """
    Clean text data by removing extra whitespace and special characters
    
    Args:
        text: Text to clean
    
    Returns:
        Cleaned text
    """
    if not text or pd.isna(text):
        return ""
    
    import re
    
    # Convert to string and strip whitespace
    cleaned = str(text).strip()
    
    # Remove multiple spaces
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # Remove special characters but keep letters, numbers, and basic punctuation
    cleaned = re.sub(r'[^\w\s\-.,!?@]', '', cleaned)
    
    return cleaned

def chunk_list(data: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split a list into chunks of specified size
    
    Args:
        data: List to chunk
        chunk_size: Size of each chunk
    
    Returns:
        List of chunks
    """
    if chunk_size <= 0:
        return [data]
    
    return [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]

def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Merge two dictionaries recursively
    
    Args:
        dict1: First dictionary
        dict2: Second dictionary
    
    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result

def calculate_trend_direction(current: float, previous: float) -> str:
    """
    Calculate trend direction and return appropriate emoji
    
    Args:
        current: Current value
        previous: Previous value
    
    Returns:
        Trend emoji
    """
    if pd.isna(current) or pd.isna(previous) or current == previous:
        return "➡️"
    elif current > previous:
        return "📈"
    else:
        return "📉"

def is_business_hour(hour: int, business_start: int = 9, business_end: int = 18) -> bool:
    """
    Check if an hour falls within business hours
    
    Args:
        hour: Hour to check (0-23)
        business_start: Business start hour
        business_end: Business end hour
    
    Returns:
        True if within business hours
    """
    return business_start <= hour < business_end

def calculate_working_days_in_month(year: int, month: int) -> int:
    """
    Calculate number of working days in a month (excluding weekends)
    
    Args:
        year: Year
        month: Month (1-12)
    
    Returns:
        Number of working days
    """
    from calendar import monthrange
    
    # Get first and last day of month
    first_day = datetime(year, month, 1)
    last_day_num = monthrange(year, month)[1]
    last_day = datetime(year, month, last_day_num)
    
    return business_days_between(first_day, last_day + timedelta(days=1))

def format_error_message(error: Exception, context: str = "") -> str:
    """
    Format error message for user display
    
    Args:
        error: Exception object
        context: Additional context about where error occurred
    
    Returns:
        Formatted error message
    """
    error_type = type(error).__name__
    error_msg = str(error)
    
    if context:
        return f"{context}: {error_type} - {error_msg}"
    else:
        return f"{error_type}: {error_msg}"
    
def _activity_score(value, thresholds, reverse=False):
        """
        Generic scorer.
        thresholds = [level-for-5, level-for-4, level-for-3, level-for-2]
        """
        if reverse:                               # recency (smaller is better)
            if value <= thresholds[0]: return 5
            if value <= thresholds[1]: return 4
            if value <= thresholds[2]: return 3
            if value <= thresholds[3]: return 2
            return 1
        else:                                     # frequency / monetary (bigger is better)
            if value >= thresholds[0]: return 5
            if value >= thresholds[1]: return 4
            if value >= thresholds[2]: return 3
            if value >= thresholds[3]: return 2
            return 1

def calc_r_score(row):
    cfg = ACTIVITY_CONFIG.get(row['Activity'], ACTIVITY_CONFIG['Badminton'])
    return _activity_score(row['Recency'], cfg['recency_thresholds'], reverse=True)

def calc_f_score(row):
    cfg = ACTIVITY_CONFIG.get(row['Activity'], ACTIVITY_CONFIG['Badminton'])
    return _activity_score(row['Frequency'], cfg['frequency_thresholds'])

def calc_m_score(row):
    cfg = ACTIVITY_CONFIG.get(row['Activity'], ACTIVITY_CONFIG['Badminton'])
    thr = cfg['spending_thresholds']
    money = row['Monetary']
    # Convert dictionary to ascending list for scorer
    thresholds = [thr['high'], thr['medium'], thr['low'], thr['low']*0.5]
    return _activity_score(money, thresholds)

def spending_level(row):
    cfg = ACTIVITY_CONFIG.get(row['Activity'], ACTIVITY_CONFIG['Badminton'])
    thr = cfg['spending_thresholds']
    money = row['Monetary']
    if money >= thr['high']:
        return f"High {row['Activity']} Spender"
    if money >= thr['medium']:
        return f"Regular {row['Activity']} User"
    if money >= thr['low']:
        return f"Occasional {row['Activity']} User"
    return f"First-time {row['Activity']}"


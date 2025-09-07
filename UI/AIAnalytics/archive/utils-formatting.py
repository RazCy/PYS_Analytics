"""
Formatting Utilities
===================

Data formatting utilities for consistent display across the application.
Handles currency, percentages, dates, and other common formatting needs.
"""

from typing import Union, Optional
from datetime import datetime, timedelta
import pandas as pd

from config.settings import NUMBER_FORMATS, DATE_FORMATS

def format_currency(amount: Union[float, int], currency: str = None, 
                   decimal_places: int = None) -> str:
    """
    Format currency values with proper symbols and separators
    
    Args:
        amount: Numeric amount to format
        currency: Currency symbol (uses config default if None)
        decimal_places: Number of decimal places (uses config default if None)
    
    Returns:
        Formatted currency string
    
    Examples:
        format_currency(1234.56) -> "₹1,234.56"
        format_currency(1000, "$") -> "$1,000.00"
    """
    if pd.isna(amount) or amount is None:
        return "N/A"
    
    symbol = currency or NUMBER_FORMATS["currency_symbol"]
    decimals = decimal_places if decimal_places is not None else NUMBER_FORMATS["decimal_places"]
    
    return f"{symbol}{amount:,.{decimals}f}"

def format_percentage(value: Union[float, int], decimal_places: int = None) -> str:
    """
    Format percentage values
    
    Args:
        value: Numeric value to format as percentage
        decimal_places: Number of decimal places (uses config default if None)
    
    Returns:
        Formatted percentage string
    
    Examples:
        format_percentage(0.1234) -> "12.3%"
        format_percentage(45.67) -> "45.7%"
    """
    if pd.isna(value) or value is None:
        return "N/A"
    
    decimals = decimal_places if decimal_places is not None else NUMBER_FORMATS["percentage_decimal_places"]
    
    # If value is between 0 and 1, assume it's a decimal (0.12 = 12%)
    # If value is > 1, assume it's already a percentage (12 = 12%)
    if abs(value) <= 1:
        percentage_value = value * 100
    else:
        percentage_value = value
    
    return f"{percentage_value:.{decimals}f}%"

def format_number(value: Union[float, int], decimal_places: int = 0, 
                 use_separators: bool = True) -> str:
    """
    Format numeric values with proper separators
    
    Args:
        value: Numeric value to format
        decimal_places: Number of decimal places
        use_separators: Whether to use thousands separators
    
    Returns:
        Formatted number string
    
    Examples:
        format_number(1234567) -> "1,234,567"
        format_number(1234.5678, 2) -> "1,234.57"
    """
    if pd.isna(value) or value is None:
        return "N/A"
    
    if use_separators:
        if decimal_places == 0:
            return f"{value:,.0f}"
        else:
            return f"{value:,.{decimal_places}f}"
    else:
        if decimal_places == 0:
            return f"{value:.0f}"
        else:
            return f"{value:.{decimal_places}f}"

def format_large_number(value: Union[float, int], decimal_places: int = 1) -> str:
    """
    Format large numbers with K, M, B, T suffixes
    
    Args:
        value: Numeric value to format
        decimal_places: Number of decimal places for the scaled value
    
    Returns:
        Formatted number string with suffix
    
    Examples:
        format_large_number(1234) -> "1.2K"
        format_large_number(1234567) -> "1.2M"
        format_large_number(1234567890) -> "1.2B"
    """
    if pd.isna(value) or value is None:
        return "N/A"
    
    abs_value = abs(value)
    sign = "-" if value < 0 else ""
    
    if abs_value >= 1_000_000_000_000:  # Trillion
        scaled = abs_value / 1_000_000_000_000
        return f"{sign}{scaled:.{decimal_places}f}T"
    elif abs_value >= 1_000_000_000:  # Billion
        scaled = abs_value / 1_000_000_000
        return f"{sign}{scaled:.{decimal_places}f}B"
    elif abs_value >= 1_000_000:  # Million
        scaled = abs_value / 1_000_000
        return f"{sign}{scaled:.{decimal_places}f}M"
    elif abs_value >= 1_000:  # Thousand
        scaled = abs_value / 1_000
        return f"{sign}{scaled:.{decimal_places}f}K"
    else:
        return format_number(value, decimal_places, use_separators=False)

def format_date(date_value: Union[datetime, pd.Timestamp, str], 
                format_type: str = "display") -> str:
    """
    Format date values for display
    
    Args:
        date_value: Date value to format
        format_type: Type of format (display, datetime, export)
    
    Returns:
        Formatted date string
    
    Examples:
        format_date(datetime.now()) -> "2024-07-26"
        format_date(datetime.now(), "datetime") -> "2024-07-26 10:30:45"
    """
    if pd.isna(date_value) or date_value is None:
        return "N/A"
    
    # Convert string to datetime if needed
    if isinstance(date_value, str):
        try:
            date_value = pd.to_datetime(date_value)
        except:
            return str(date_value)
    
    # Get format string from config
    format_strings = {
        "display": DATE_FORMATS["display_format"],
        "datetime": DATE_FORMATS["datetime_format"],
        "export": DATE_FORMATS["export_format"]
    }
    
    format_string = format_strings.get(format_type, DATE_FORMATS["display_format"])
    
    try:
        return date_value.strftime(format_string)
    except:
        return str(date_value)

def format_time_ago(date_value: Union[datetime, pd.Timestamp, str], 
                   reference_date: datetime = None) -> str:
    """
    Format date as "time ago" string
    
    Args:
        date_value: Date value to format
        reference_date: Reference date (uses current time if None)
    
    Returns:
        Human-readable time difference string
    
    Examples:
        format_time_ago(datetime.now() - timedelta(days=1)) -> "1 day ago"
        format_time_ago(datetime.now() - timedelta(hours=2)) -> "2 hours ago"
    """
    if pd.isna(date_value) or date_value is None:
        return "N/A"
    
    # Convert string to datetime if needed
    if isinstance(date_value, str):
        try:
            date_value = pd.to_datetime(date_value)
        except:
            return "Unknown"
    
    reference = reference_date or datetime.now()
    
    # Calculate difference
    if hasattr(date_value, 'tz_localize') and date_value.tz is None:
        date_value = date_value.tz_localize(None)
    if hasattr(reference, 'tz_localize') and reference.tz is None:
        reference = reference.tz_localize(None)
    
    diff = reference - date_value
    
    if diff.days < 0:
        return "In the future"
    elif diff.days == 0:
        if diff.seconds < 3600:  # Less than 1 hour
            minutes = diff.seconds // 60
            if minutes == 0:
                return "Just now"
            elif minutes == 1:
                return "1 minute ago"
            else:
                return f"{minutes} minutes ago"
        else:  # Less than 1 day
            hours = diff.seconds // 3600
            if hours == 1:
                return "1 hour ago"
            else:
                return f"{hours} hours ago"
    elif diff.days == 1:
        return "Yesterday"
    elif diff.days < 7:
        return f"{diff.days} days ago"
    elif diff.days < 30:
        weeks = diff.days // 7
        if weeks == 1:
            return "1 week ago"
        else:
            return f"{weeks} weeks ago"
    elif diff.days < 365:
        months = diff.days // 30
        if months == 1:
            return "1 month ago"
        else:
            return f"{months} months ago"
    else:
        years = diff.days // 365
        if years == 1:
            return "1 year ago"
        else:
            return f"{years} years ago"

def format_duration(seconds: Union[int, float]) -> str:
    """
    Format duration in seconds to human-readable string
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted duration string
    
    Examples:
        format_duration(3661) -> "1h 1m 1s"
        format_duration(90) -> "1m 30s"
    """
    if pd.isna(seconds) or seconds is None:
        return "N/A"
    
    seconds = int(seconds)
    
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        if remaining_seconds == 0:
            return f"{minutes}m"
        else:
            return f"{minutes}m {remaining_seconds}s"
    else:
        hours = seconds // 3600
        remaining_seconds = seconds % 3600
        minutes = remaining_seconds // 60
        remaining_seconds = remaining_seconds % 60
        
        result = f"{hours}h"
        if minutes > 0:
            result += f" {minutes}m"
        if remaining_seconds > 0:
            result += f" {remaining_seconds}s"
        
        return result

def format_file_size(bytes_size: Union[int, float]) -> str:
    """
    Format file size in bytes to human-readable string
    
    Args:
        bytes_size: File size in bytes
    
    Returns:
        Formatted file size string
    
    Examples:
        format_file_size(1024) -> "1.0 KB"
        format_file_size(1048576) -> "1.0 MB"
    """
    if pd.isna(bytes_size) or bytes_size is None:
        return "N/A"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} PB"

def format_business_hours(hour_list: list) -> list:
    """
    Convert 24-hour format hours to business-friendly format
    
    Args:
        hour_list: List of hours in 24-hour format (0-23)
    
    Returns:
        List of human-readable time periods
    
    Examples:
        format_business_hours([0, 1, 14, 15]) -> 
        ["12:00-1:00 AM (Midnight)", "1:00-2:00 AM (Early Morning)", 
         "2:00-3:00 PM (Afternoon)", "3:00-4:00 PM (Afternoon)"]
    """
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

def format_list_to_string(items: list, separator: str = ", ", 
                         max_items: int = None, truncate_text: str = "...") -> str:
    """
    Format a list to a readable string
    
    Args:
        items: List of items to format
        separator: Separator between items
        max_items: Maximum number of items to show
        truncate_text: Text to show when truncating
    
    Returns:
        Formatted string
    
    Examples:
        format_list_to_string(["A", "B", "C"]) -> "A, B, C"
        format_list_to_string(["A", "B", "C"], max_items=2) -> "A, B..."
    """
    if not items:
        return "None"
    
    # Convert all items to strings
    str_items = [str(item) for item in items]
    
    if max_items and len(str_items) > max_items:
        displayed_items = str_items[:max_items]
        return separator.join(displayed_items) + truncate_text
    else:
        return separator.join(str_items)

def format_phone_number(phone: str, country_code: str = "+91") -> str:
    """
    Format phone number for display
    
    Args:
        phone: Raw phone number string
        country_code: Default country code
    
    Returns:
        Formatted phone number
    
    Examples:
        format_phone_number("9876543210") -> "+91 98765 43210"
    """
    if not phone or pd.isna(phone):
        return "N/A"
    
    # Remove any non-digit characters
    digits_only = ''.join(filter(str.isdigit, str(phone)))
    
    if len(digits_only) == 10:
        # Indian mobile number format
        return f"{country_code} {digits_only[:5]} {digits_only[5:]}"
    elif len(digits_only) == 11 and digits_only.startswith('0'):
        # Indian number with leading 0
        return f"{country_code} {digits_only[1:6]} {digits_only[6:]}"
    else:
        return str(phone)

def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncating
    
    Returns:
        Truncated text
    
    Examples:
        truncate_text("This is a very long text", 10) -> "This is..."
    """
    if not text or pd.isna(text):
        return "N/A"
    
    text = str(text)
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def format_address(address_parts: dict) -> str:
    """
    Format address from parts
    
    Args:
        address_parts: Dictionary with address components
    
    Returns:
        Formatted address string
    
    Examples:
        format_address({"street": "123 Main St", "city": "Mumbai", "state": "MH"}) 
        -> "123 Main St, Mumbai, MH"
    """
    if not address_parts:
        return "N/A"
    
    parts = []
    
    # Standard address fields in order
    fields = ['street', 'area', 'city', 'state', 'country', 'pincode', 'zipcode']
    
    for field in fields:
        value = address_parts.get(field)
        if value and str(value).strip():
            parts.append(str(value).strip())
    
    return ", ".join(parts) if parts else "N/A"
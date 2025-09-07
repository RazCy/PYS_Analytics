"""
Configuration package for AI Analytics Dashboard
"""

# Import all configuration items for easy access
from .settings import (
    APP_CONFIG,
    API_CONFIG,
    COLOR_SCHEMES,
    BUSINESS_THRESHOLDS,
    NAVIGATION_PAGES,
    CHART_CONFIG,
    load_custom_css
)

# Make everything available at package level
__all__ = [
    'APP_CONFIG',
    'API_CONFIG', 
    'COLOR_SCHEMES',
    'BUSINESS_THRESHOLDS',
    'NAVIGATION_PAGES',
    'CHART_CONFIG',
    'load_custom_css'
]

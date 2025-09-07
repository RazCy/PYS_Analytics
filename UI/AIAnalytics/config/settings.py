"""
Configuration Settings
=====================

Centralized configuration management for the AI Analytics Dashboard.
All application settings, API endpoints, and UI configurations are defined here.
"""

import streamlit as st
import os
from pathlib import Path

# =====================================
# API Configuration
# =====================================

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5000/api")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "60"))

# =====================================
# Streamlit App Configuration
# =====================================

APP_CONFIG = {
    "page_title": "AI Analytics Dashboard",
    "page_icon": "📊",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "menu_items": {
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
}

# API configuration - ADD THIS MISSING SECTION
API_CONFIG = {
    "base_url": "http://127.0.0.1:5000/api",
    "timeout": 60,
    "retry_attempts": 3,
    "auth_token_header": "X-Auth-Token",
    "auth_token_cookie_name": "token",
    "enable_auth": True,
    "test_token": "eyJhbGciOiJIUzI1NiJ9.eyJqdGkiOiI2YTljYWFjYS0wNWM2LTQ0ZjItOTQ1YS00ZmVmNDJkODZjODEiLCJpYXQiOjE3NTcwMTE4OTgsInN1YiI6IjYzODI1MTcxODEiLCJpc3MiOiJhbmFuZHBsYXlzIiwiUk9MRV9QUk9WSURFUiI6IkF2YWlsYWJsZSIsIlJPTEVfVkVORE9SIjoiQXZhaWxhYmxlIiwiZXhwIjoxNzU4NDgzMTI3fQ.PltryJBYg0_DGLo98gEdC-ku3Bi3YNUwVOpxJPNEOIY"  # For testing purposes - can be set to override cookie token
}

# Chart configurations
CHART_CONFIG = {
    "height": 400,
    "color_scales": {
        "sequential": "Blues",
        "diverging": "RdYlBu", 
        "categorical": "Set3"
    }
}
# =====================================
# UI Theme Configuration
# =====================================

# Color schemes for charts and components
COLOR_SCHEMES = {
    "primary": "#FF6B6B",
    "secondary": "#4ECDC4", 
    "success": "#45B7D1",
    "warning": "#FFA07A",
    "danger": "#FF6B6B",
    "info": "#17A2B8",
    "light": "#F8F9FA",
    "dark": "#343A40"
}

# Chart color palettes
CHART_COLORS = {
    "blues": ["#0066CC", "#3399FF", "#66B2FF", "#99CCFF"],
    "greens": ["#00CC66", "#33FF99", "#66FFAA", "#99FFCC"],
    "reds": ["#CC0000", "#FF3333", "#FF6666", "#FF9999"],
    "purples": ["#6600CC", "#9933FF", "#AA66FF", "#CC99FF"]
}

# =====================================
# Business Logic Thresholds
# =====================================

BUSINESS_THRESHOLDS = {
    # Booking analytics thresholds
    "high_cancellation_rate": 0.25,
    "low_repeat_customer_rate": 0.15,
    "same_day_booking_threshold": 0.7,
    "weekend_concentration_threshold": 0.7,
    "peak_hour_concentration": 0.4,
    
    # Customer segmentation thresholds
    "high_value_customer_spending": 500,
    "medium_value_customer_spending": 100,
    "frequent_customer_visits": 10,
    "recent_customer_days": 30,
    
    # Risk assessment thresholds
    "high_churn_risk": 0.7,
    "medium_churn_risk": 0.4,
    "days_since_last_booking_risk": 30
}

# =====================================
# Data Display Configuration
# =====================================

# Pagination settings
PAGINATION = {
    "default_page_size": 20,
    "max_page_size": 100,
    "page_size_options": [10, 20, 50, 100]
}

# Number formatting
NUMBER_FORMATS = {
    "currency_symbol": "₹",
    "decimal_places": 2,
    "thousands_separator": ",",
    "percentage_decimal_places": 1
}

# Date formatting
DATE_FORMATS = {
    "display_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M:%S",
    "export_format": "%Y%m%d_%H%M%S"
}

# =====================================
# File Upload Configuration
# =====================================

FILE_UPLOAD = {
    "max_file_size_mb": 100,
    "allowed_extensions": [".csv", ".xlsx", ".xls"],
    "required_columns": ["CustomerName", "booking_date", "booking_value"],
    "optional_columns": ["service_type", "booking_status", "customer_id"]
}

# =====================================
# Export Configuration
# =====================================

EXPORT_SETTINGS = {
    "default_format": "csv",
    "available_formats": ["csv", "xlsx", "json"],
    "filename_timestamp": True,
    "include_metadata": True
}

# Navigation pages
NAVIGATION_PAGES = [
    "📁 Upload Data",
    "📊 Dashboard", 
    "👥 Customer Patterns",
    "🎯 RFM Analysis",
    "🔮 Predictions",
    "⚠️ Churn Analysis",
    "🎯 Recommendations"
]
# =====================================
# Custom CSS Styles
# =====================================

def load_custom_css():
    """Load custom CSS styles for the application with dark blue theme"""
    
    css_content = f"""
    <style>
    /* Main container styling */
    .main .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }}
    
    /* Sidebar styling */
    .css-1d391kg {{
        background: linear-gradient(180deg, {COLOR_SCHEMES['light']}, #FFFFFF);
        border-right: 2px solid #E9ECEF;
    }}
    
    /* Metric cards styling */
    div[data-testid="metric-container"] {{
        background-color: {COLOR_SCHEMES['light']};
        border: 1px solid #E9ECEF;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        transition: transform 0.2s ease;
    }}
    
    div[data-testid="metric-container"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }}
    
    /* Button styling */
    .stButton > button {{
        background: linear-gradient(90deg, {COLOR_SCHEMES['primary']}, {COLOR_SCHEMES['secondary']});
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }}
    
    /* Success message styling */
    .stSuccess {{
        background-color: #D4EDDA;
        border: 1px solid #C3E6CB;
        color: #155724;
        border-radius: 0.5rem;
        padding: 1rem;
    }}
    
    /* Warning message styling */
    .stWarning {{
        background-color: #FFF3CD;
        border: 1px solid #FFEAA7;
        color: #856404;
        border-radius: 0.5rem;
        padding: 1rem;
    }}
    
    /* Error message styling */
    .stError {{
        background-color: #F8D7DA;
        border: 1px solid #F5C6CB;
        color: #721C24;
        border-radius: 0.5rem;
        padding: 1rem;
    }}
    
    /* Info message styling */
    .stInfo {{
        background-color: #D1ECF1;
        border: 1px solid #BEE5EB;
        color: #0C5460;
        border-radius: 0.5rem;
        padding: 1rem;
    }}
    
    /* Chart container styling */
    .plotly-graph-div {{
        border-radius: 0.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border: 1px solid #E9ECEF;
        background-color: white;
    }}
    
    /* DataFrame styling */
    .dataframe {{
        border-radius: 0.5rem;
        border: 1px solid #E9ECEF;
        background-color: white;
    }}
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        padding: 0 24px;
        background-color: {COLOR_SCHEMES['light']};
        border-radius: 8px 8px 0 0;
        border: 1px solid #E9ECEF;
        border-bottom: none;
    }}
    
    .stTabs [aria-selected="true"] {{
        background-color: white;
        border-bottom: 2px solid {COLOR_SCHEMES['primary']};
    }}
    
    /* Card container styling */
    .card-container {{
        background-color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #E9ECEF;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
    }}
    
    /* Priority indicators */
    .priority-critical {{
        border-left: 4px solid #DC3545;
    }}
    
    .priority-high {{
        border-left: 4px solid #FD7E14;
    }}
    
    .priority-medium {{
        border-left: 4px solid #FFC107;
    }}
    
    .priority-low {{
        border-left: 4px solid #28A745;
    }}
    
    /* Loading spinner customization */
    .stSpinner > div {{
        border-color: {COLOR_SCHEMES['primary']};
    }}
    
    
    /* Hide Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    
    </style>
    """
    
    st.markdown(css_content, unsafe_allow_html=True)

# =====================================
# Environment-specific Settings
# =====================================

def get_environment():
    """Get current environment (development, staging, production)"""
    return os.getenv("STREAMLIT_ENV", "development")

def get_debug_mode():
    """Check if debug mode is enabled"""
    return os.getenv("DEBUG", "False").lower() == "true"

def get_api_config():
    """Get API configuration based on environment"""
    env = get_environment()
    
    configs = {
        "development": {
            "base_url": "http://127.0.0.1:5000/api",
            "timeout": 60,
            "retry_attempts": 3
        },
        "staging": {
            "base_url": "https://staging-api.aianalytics.com/api",
            "timeout": 30,
            "retry_attempts": 5
        },
        "production": {
            "base_url": "https://api.aianalytics.com/api",
            "timeout": 30,
            "retry_attempts": 3
        }
    }
    
    return configs.get(env, configs["development"])

# =====================================
# Feature Flags
# =====================================

FEATURE_FLAGS = {
    "enable_ai_recommendations": True,
    "enable_advanced_analytics": True,
    "enable_export_functionality": True,
    "enable_real_time_updates": False,
    "enable_data_validation": True,
    "enable_user_authentication": False
}

def is_feature_enabled(feature_name):
    """Check if a feature is enabled"""
    return FEATURE_FLAGS.get(feature_name, False)

ACTIVITY_CONFIG = {
    'Badminton': {
        'avg_slot_price': 250,
        'recency_thresholds': [5, 10, 20, 45],         # days
        'frequency_thresholds': [12, 8, 6, 4],         # monthly visits
        'spending_thresholds': {'low': 500,
                                'medium': 2000,
                                'high': 5000},
    },
    'Gym': {
        'avg_slot_price': 150,
        'recency_thresholds': [3, 7, 14, 30],
        'frequency_thresholds': [25, 20, 15, 10],
        'spending_thresholds': {'low': 600,
                                'medium': 3000,
                                'high': 9000},
    },
    'Spa': {
        'avg_slot_price': 800,
        'recency_thresholds': [30, 60, 90, 180],
        'frequency_thresholds': [3, 2, 1, 1],
        'spending_thresholds': {'low': 800,
                                'medium': 4000,
                                'high': 12000},
    },
    'Salon': {
        'avg_slot_price': 400,
        'recency_thresholds': [15, 30, 60, 90],
        'frequency_thresholds': [6, 4, 3, 2],
        'spending_thresholds': {'low': 400,
                                'medium': 2400,
                                'high': 8000},
    }
}

ACTIVITY_RISK_CONFIG = {
    'Badminton': {
        'critical_recency': 21,    # 3 weeks (should play 2-3x/week)
        'warning_recency': 14,     # 2 weeks
        'watch_recency': 7,        # 1 week
        'min_frequency': 8,        # Expected monthly visits
        'high_value_threshold': 2000,
        'activity_weight': 0.4     # High engagement activity
    },
    'Gym': {
        'critical_recency': 90,     # 3 months (regular gym-goer)
        'warning_recency': 7,      # 1 week
        'watch_recency': 3,        # 3 days
        'min_frequency': 20,       # Expected monthly visits
        'high_value_threshold': 3000,
        'activity_weight': 0.5     # Highest engagement activity
    },
    'Spa': {
        'critical_recency': 120,   # 4 months (luxury service)
        'warning_recency': 90,     # 3 months
        'watch_recency': 60,       # 2 months
        'min_frequency': 2,        # Expected monthly visits
        'high_value_threshold': 8000,
        'activity_weight': 0.2     # Lower frequency, high value
    },
    'Salon': {
        'critical_recency': 60,    # 2 months (grooming)
        'warning_recency': 45,     # 6 weeks
        'watch_recency': 30,       # 1 month
        'min_frequency': 4,        # Expected monthly visits
        'high_value_threshold': 4000,
        'activity_weight': 0.3     # Regular maintenance service
    }
}
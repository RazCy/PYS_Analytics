"""
Application Configuration Settings
==================================

Centralized configuration for the AI Analytics Dashboard.
All settings, themes, and constants are defined here.
"""

import os
from typing import Dict, Any

# =====================================
# Application Configuration
# =====================================

APP_CONFIG = {
    "page_title": "AI Analytics Dashboard",
    "page_icon": "📊",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "menu_items": {
        'Get Help': 'https://github.com/your-repo/streamlit-analytics',
        'Report a bug': 'https://github.com/your-repo/streamlit-analytics/issues',
        'About': """
        # AI Analytics Dashboard
        
        **Version**: 2.0  
        **Built with**: Streamlit, Plotly, Pandas  
        **Purpose**: Transform booking data into actionable business insights
        
        This application provides comprehensive analytics for booking businesses,
        including customer segmentation, churn prediction, and AI-powered recommendations.
        """
    }
}

# =====================================
# API Configuration
# =====================================

API_CONFIG = {
    "base_url": os.getenv("API_BASE_URL", "http://127.0.0.1:5000/api"),
    "timeout": int(os.getenv("API_TIMEOUT", "60")),
    "max_retries": int(os.getenv("API_MAX_RETRIES", "3")),
    "retry_delay": float(os.getenv("API_RETRY_DELAY", "1.0")),
}

# =====================================
# Theme and Styling
# =====================================

COLOR_SCHEMES = {
    "primary": "#667eea",      # Main brand color
    "secondary": "#764ba2",    # Secondary brand color
    "success": "#28a745",      # Success indicators
    "warning": "#ffc107",      # Warning indicators
    "danger": "#dc3545",       # Error/danger indicators
    "info": "#17a2b8",         # Information indicators
    "light": "#f8f9fa",        # Light backgrounds
    "dark": "#343a40",         # Dark text/elements
    "white": "#ffffff",        # Pure white
    "muted": "#6c757d"         # Muted text
}

CHART_COLORS = {
    "line_colors": ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe"],
    "bar_colors": ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe"],
    "pie_colors": ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#4facfe", "#43e97b"],
    "gradient_start": "#667eea",
    "gradient_end": "#764ba2",
    "default_colorscale": "Viridis",
    "heatmap_colorscale": "RdYlBu_r"
}

THEME_CONFIG = {
    "font_family": "'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif",
    "header_color": COLOR_SCHEMES["primary"],
    "text_color": COLOR_SCHEMES["dark"],
    "background_color": COLOR_SCHEMES["white"],
    "border_radius": "0.5rem",
    "box_shadow": "0 2px 4px rgba(0,0,0,0.1)",
    "debug_mode": os.getenv("DEBUG", "false").lower() == "true"
}

# =====================================
# Number and Date Formatting
# =====================================

NUMBER_FORMATS = {
    "currency_symbol": "₹",
    "decimal_places": 2,
    "percentage_decimal_places": 1,
    "large_number_threshold": 1000,
    "thousands_separator": ",",
    "decimal_separator": "."
}

DATE_FORMATS = {
    "display_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%d %H:%M:%S",
    "export_format": "%Y%m%d_%H%M%S",
    "user_friendly_format": "%B %d, %Y",
    "time_format": "%H:%M",
    "month_year_format": "%B %Y"
}

# =====================================
# Business Logic Configuration
# =====================================

BUSINESS_THRESHOLDS = {
    # Customer segmentation thresholds
    "high_value_customer": 1000,      # Minimum spend for high-value customer
    "frequent_customer": 10,           # Minimum bookings for frequent customer
    "recent_customer_days": 30,        # Days to consider "recent"
    "at_risk_days": 60,               # Days since last booking to be "at risk"
    "lost_customer_days": 180,         # Days to consider customer "lost"
    
    # Performance thresholds
    "good_cancellation_rate": 0.1,    # Less than 10% cancellation is good
    "poor_cancellation_rate": 0.25,   # More than 25% cancellation is poor
    "good_repeat_rate": 0.3,          # More than 30% repeat rate is good
    "poor_repeat_rate": 0.15,         # Less than 15% repeat rate needs attention
    
    # Operational thresholds
    "peak_hour_threshold": 0.4,       # 40% of bookings in single hour = peak
    "same_day_booking_high": 0.7,     # 70% same-day bookings is high
    "weekend_concentration": 0.7,      # 70% weekend bookings needs attention
    
    # Revenue thresholds
    "high_booking_value": 500,        # High-value booking threshold
    "low_booking_value": 100,         # Low-value booking threshold
    "revenue_growth_good": 0.1,       # 10% revenue growth is good
    "revenue_growth_excellent": 0.2   # 20% revenue growth is excellent
}

# =====================================
# RFM Analysis Configuration
# =====================================

RFM_CONFIG = {
    "recency_weights": {
        "excellent": 5,    # 0-7 days
        "good": 4,         # 8-30 days
        "average": 3,      # 31-60 days
        "poor": 2,         # 61-120 days
        "very_poor": 1     # 120+ days
    },
    "frequency_weights": {
        "very_high": 5,    # 20+ bookings
        "high": 4,         # 10-19 bookings
        "medium": 3,       # 5-9 bookings
        "low": 2,          # 2-4 bookings
        "very_low": 1      # 1 booking
    },
    "monetary_thresholds": {
        "very_high": 2000,  # ₹2000+
        "high": 1000,       # ₹1000-1999
        "medium": 500,      # ₹500-999
        "low": 250,         # ₹250-499
        "very_low": 0       # Below ₹250
    }
}

# =====================================
# ML Model Configuration
# =====================================

ML_CONFIG = {
    "churn_prediction": {
        "model_type": "random_forest",
        "features": [
            "days_since_last_booking",
            "total_bookings",
            "avg_booking_value",
            "cancellation_rate",
            "booking_frequency"
        ],
        "threshold": 0.5,
        "retrain_interval_days": 30
    },
    "booking_prediction": {
        "model_type": "time_series",
        "forecast_days": 30,
        "seasonality": True,
        "trend": True
    },
    "recommendation_engine": {
        "min_confidence": 0.7,
        "max_recommendations": 10,
        "categories": [
            "critical",
            "high_priority", 
            "opportunities",
            "operational",
            "strategic"
        ]
    }
}

# =====================================
# File Upload Configuration
# =====================================

UPLOAD_CONFIG = {
    "max_file_size_mb": 50,
    "allowed_file_types": ["csv", "xlsx", "xls"],
    "required_columns": [
        "CustomerName",
        "booking_date", 
        "booking_value"
    ],
    "optional_columns": [
        "service_type",
        "booking_status",
        "customer_email",
        "booking_channel"
    ],
    "date_columns": [
        "booking_date",
        "created_at",
        "updated_at"
    ],
    "numeric_columns": [
        "booking_value",
        "duration",
        "discount_amount"
    ]
}

# =====================================
# Caching Configuration
# =====================================

CACHE_CONFIG = {
    "ttl_seconds": 300,      # 5 minutes default TTL
    "max_entries": 100,      # Maximum cache entries
    "dashboard_ttl": 300,    # Dashboard data cache
    "analysis_ttl": 900,     # Analysis results cache (15 min)
    "ml_predictions_ttl": 1800,  # ML predictions cache (30 min)
}

# =====================================
# Export Configuration
# =====================================

EXPORT_CONFIG = {
    "formats": ["csv", "xlsx", "json", "pdf"],
    "default_format": "csv",
    "filename_prefix": "analytics_export",
    "include_timestamp": True,
    "compression": False,
    "max_rows_excel": 1000000,
    "max_rows_csv": 10000000
}

# =====================================
# Notification Configuration
# =====================================

NOTIFICATION_CONFIG = {
    "email": {
        "enabled": os.getenv("EMAIL_NOTIFICATIONS_ENABLED", "false").lower() == "true",
        "smtp_server": os.getenv("SMTP_SERVER", ""),
        "smtp_port": int(os.getenv("SMTP_PORT", "587")),
        "sender_email": os.getenv("SENDER_EMAIL", ""),
        "sender_password": os.getenv("SENDER_PASSWORD", "")
    },
    "alerts": {
        "high_churn_risk": True,
        "revenue_drop": True,
        "system_errors": True,
        "data_quality_issues": True
    }
}

# =====================================
# Security Configuration
# =====================================

SECURITY_CONFIG = {
    "enable_auth": os.getenv("ENABLE_AUTH", "false").lower() == "true",
    "session_timeout_minutes": int(os.getenv("SESSION_TIMEOUT", "120")),
    "max_login_attempts": int(os.getenv("MAX_LOGIN_ATTEMPTS", "3")),
    "password_min_length": int(os.getenv("PASSWORD_MIN_LENGTH", "8")),
    "require_https": os.getenv("REQUIRE_HTTPS", "false").lower() == "true"
}

# =====================================
# Environment-Specific Overrides
# =====================================

ENVIRONMENT = os.getenv("ENVIRONMENT", "development").lower()

if ENVIRONMENT == "production":
    # Production overrides
    CACHE_CONFIG["ttl_seconds"] = 600  # Longer cache in production
    THEME_CONFIG["debug_mode"] = False
    API_CONFIG["timeout"] = 30  # Shorter timeout in production
    
elif ENVIRONMENT == "staging":
    # Staging overrides
    THEME_CONFIG["debug_mode"] = True
    API_CONFIG["base_url"] = os.getenv("STAGING_API_URL", API_CONFIG["base_url"])
    
elif ENVIRONMENT == "development":
    # Development overrides
    THEME_CONFIG["debug_mode"] = True
    CACHE_CONFIG["ttl_seconds"] = 60  # Shorter cache for development

# =====================================
# Feature Flags
# =====================================

FEATURE_FLAGS = {
    "enable_ml_predictions": os.getenv("ENABLE_ML_PREDICTIONS", "true").lower() == "true",
    "enable_real_time_updates": os.getenv("ENABLE_REAL_TIME", "false").lower() == "true",
    "enable_advanced_charts": os.getenv("ENABLE_ADVANCED_CHARTS", "true").lower() == "true",
    "enable_data_export": os.getenv("ENABLE_DATA_EXPORT", "true").lower() == "true",
    "enable_email_reports": os.getenv("ENABLE_EMAIL_REPORTS", "false").lower() == "true",
    "enable_api_caching": os.getenv("ENABLE_API_CACHING", "true").lower() == "true",
    "enable_user_feedback": os.getenv("ENABLE_USER_FEEDBACK", "true").lower() == "true"
}

# =====================================
# Logging Configuration
# =====================================

LOGGING_CONFIG = {
    "level": os.getenv("LOG_LEVEL", "INFO").upper(),
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_path": os.getenv("LOG_FILE_PATH", "logs/analytics_dashboard.log"),
    "max_file_size_mb": int(os.getenv("LOG_MAX_FILE_SIZE", "10")),
    "backup_count": int(os.getenv("LOG_BACKUP_COUNT", "5")),
    "enable_console_logging": os.getenv("ENABLE_CONSOLE_LOGGING", "true").lower() == "true"
}

# =====================================
# Validation Functions
# =====================================

def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Validate API configuration
    if not API_CONFIG["base_url"]:
        errors.append("API_BASE_URL is required")
    
    # Validate thresholds
    if BUSINESS_THRESHOLDS["good_cancellation_rate"] >= BUSINESS_THRESHOLDS["poor_cancellation_rate"]:
        errors.append("Good cancellation rate must be less than poor cancellation rate")
    
    # Validate ML configuration
    if ML_CONFIG["churn_prediction"]["threshold"] < 0 or ML_CONFIG["churn_prediction"]["threshold"] > 1:
        errors.append("Churn prediction threshold must be between 0 and 1")
    
    # Validate upload configuration
    if UPLOAD_CONFIG["max_file_size_mb"] <= 0:
        errors.append("Max file size must be positive")
    
    if errors:
        raise ValueError(f"Configuration validation errors: {', '.join(errors)}")

def get_config_summary() -> Dict[str, Any]:
    """Get a summary of current configuration"""
    return {
        "environment": ENVIRONMENT,
        "api_base_url": API_CONFIG["base_url"],
        "debug_mode": THEME_CONFIG["debug_mode"],
        "feature_flags": FEATURE_FLAGS,
        "cache_ttl": CACHE_CONFIG["ttl_seconds"],
        "upload_max_size": f"{UPLOAD_CONFIG['max_file_size_mb']}MB"
    }

# Validate configuration on import
try:
    validate_config()
except ValueError as e:
    print(f"⚠️  Configuration Warning: {e}")

# Export commonly used configurations
__all__ = [
    'APP_CONFIG', 'API_CONFIG', 'COLOR_SCHEMES', 'THEME_CONFIG',
    'NUMBER_FORMATS', 'DATE_FORMATS', 'BUSINESS_THRESHOLDS',
    'RFM_CONFIG', 'ML_CONFIG', 'UPLOAD_CONFIG', 'CACHE_CONFIG',
    'EXPORT_CONFIG', 'FEATURE_FLAGS', 'get_config_summary'
]
"""
Example configuration file for the Analytics API.
Copy this file to settings.py and modify as needed.
"""

# API Configuration
API_TITLE = "Analytics API"
API_VERSION = "2.0.0"
DEBUG = False
HOST = "0.0.0.0"
PORT = 5000

# AI Configuration
OPENAI_API_KEY = "your_openai_api_key_here"
AI_MODEL = "gpt-3.5-turbo"

# CORS Configuration
CORS_ORIGINS = ["*"]

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = "logs/analytics_api.log"

# File Upload Configuration
MAX_FILE_SIZE = 52428800  # 50MB
ALLOWED_EXTENSIONS = [".csv", ".xlsx", ".xls"]

# ML Model Configuration
MODEL_RETRAIN_THRESHOLD = 100
PREDICTION_CONFIDENCE_THRESHOLD = 0.7

# Database Configuration
DATABASE_URL = None
DB_HOST = "pyspreprod.clw46wuy2v8o.ap-south-1.rds.amazonaws.com"
DB_PORT = 3306
DB_NAME = "pysPreProd"
DB_USER = "admin"
DB_PASSWORD = "pick4win"

# JWT Security Configuration
JWT_SECRET_KEY = "COEUZ#username#ARSMVS_CRICKET"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# User Service Configuration
USER_SERVICE_URL = None  # Optional external user service URL
USER_SERVICE_TIMEOUT = 30

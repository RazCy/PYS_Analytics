"""
Configuration management for the Analytics API.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings  # pyright: ignore[reportMissingImports]
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Configuration
    api_title: str = Field(default="Analytics API", env="API_TITLE")
    api_version: str = Field(default="2.0.0", env="API_VERSION")
    api_description: str = Field(
        default="AI-Powered Analytics API for Booking Data Analysis",
        env="API_DESCRIPTION"
    )
    debug: bool = Field(default=False, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=5000, env="PORT")
    
    # Database Configuration
    database_url: Optional[str] = Field(default=None, env="DATABASE_URL")
    database_host: str = Field(default="pyspreprod.clw46wuy2v8o.ap-south-1.rds.amazonaws.com", env="DB_HOST")
    database_port: int = Field(default=3306, env="DB_PORT")
    database_name: str = Field(default="pysPreProd", env="DB_NAME")
    database_user: str = Field(default="admin", env="DB_USER")
    database_password: str = Field(default="pick4win", env="DB_PASSWORD")
    
    # Testing Configuration
    testing_mode: bool = Field(default=False, env="TESTING_MODE")
    sqlite_db_path: str = Field(default="pys_booking.db", env="SQLITE_DB_PATH")
    
    # AI Configuration
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    ai_model: str = Field(default="gpt-3.5-turbo", env="AI_MODEL")
    
    # CORS Configuration
    cors_origins: list = Field(default=["*"], env="CORS_ORIGINS")
    cors_methods: list = Field(default=["GET", "POST", "PUT", "DELETE", "OPTIONS"], env="CORS_METHODS")
    cors_allow_headers: list = Field(default=["Content-Type", "Authorization", "X-Auth-Token", "X-Requested-With"], env="CORS_ALLOW_HEADERS")
    cors_supports_credentials: bool = Field(default=True, env="CORS_SUPPORTS_CREDENTIALS")
    cors_max_age: int = Field(default=3600, env="CORS_MAX_AGE")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")
    
    # File Upload Configuration
    max_file_size: int = Field(default=50 * 1024 * 1024, env="MAX_FILE_SIZE")  # 50MB
    allowed_extensions: list = Field(default=[".csv", ".xlsx", ".xls"], env="ALLOWED_EXTENSIONS")
    
    # ML Model Configuration
    model_retrain_threshold: int = Field(default=100, env="MODEL_RETRAIN_THRESHOLD")
    prediction_confidence_threshold: float = Field(default=0.7, env="PREDICTION_CONFIDENCE_THRESHOLD")
    
    # JWT Security Configuration
    jwt_secret_key: str = Field(default="COEUZ#username#ARSMVS_CRICKET", env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expiration_hours: int = Field(default=24, env="JWT_EXPIRATION_HOURS")
    jwt_expiration_ms: int = Field(default=30000, env="JWT_EXPIRATION_MS")  # 30 seconds to match parent app
    jwt_header_name: str = Field(default="X-Auth-Token", env="JWT_HEADER_NAME")  # Match parent app header
    
    # User Service Configuration
    user_service_url: Optional[str] = Field(default=None, env="USER_SERVICE_URL")
    user_service_timeout: int = Field(default=30, env="USER_SERVICE_TIMEOUT")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()

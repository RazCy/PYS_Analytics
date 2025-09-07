"""
Custom exceptions for the Analytics API.
"""

from typing import Optional, Dict, Any


class AnalyticsAPIException(Exception):
    """Base exception for Analytics API."""
    
    def __init__(
        self, 
        message: str, 
        status_code: int = 500, 
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(AnalyticsAPIException):
    """Raised when data validation fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=400, details=details)


class DataProcessingError(AnalyticsAPIException):
    """Raised when data processing fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=422, details=details)


class ModelTrainingError(AnalyticsAPIException):
    """Raised when ML model training fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)


class PredictionError(AnalyticsAPIException):
    """Raised when ML prediction fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)


class FileUploadError(AnalyticsAPIException):
    """Raised when file upload fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=400, details=details)


class AIServiceError(AnalyticsAPIException):
    """Raised when AI service fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)

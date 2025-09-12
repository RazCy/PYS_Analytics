"""
Input validation and sanitization utilities for production use.
"""

import re
import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
from werkzeug.datastructures import FileStorage

from .exceptions import ValidationError
from .logging import logger


def make_json_serializable(obj: Any) -> Any:
    """
    Convert pandas/numpy objects to JSON-serializable format.
    
    Args:
        obj: Object to convert
        
    Returns:
        JSON-serializable object
    """
    if isinstance(obj, (np.integer, np.floating)):
        return obj.item()
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Series):
        return obj.tolist()
    elif isinstance(obj, pd.DataFrame):
        return obj.to_dict('records')
    elif isinstance(obj, dict):
        return {str(k): make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(item) for item in obj]
    elif hasattr(obj, 'dtype'):  # Other pandas/numpy dtypes
        return str(obj)
    else:
        return obj


class InputValidator:
    """Comprehensive input validation and sanitization."""
    
    # File validation constants
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {'.csv', '.xlsx', '.xls'}
    ALLOWED_MIME_TYPES = {
        'text/csv',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    }
    
    # Data validation constants
    MAX_ROWS = 1000000  # 1 million rows
    MAX_COLUMNS = 100
    REQUIRED_COLUMNS = [
        'CustomerName', 'BookingStatus', 'Activity', 'BookingAmount',
        'PersonCount', 'PaymentMode', 'BookedForDate', 'BookingTimeStamp'
    ]
    
    # String validation patterns
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    PHONE_PATTERN = re.compile(r'^\+?[\d\s\-\(\)]{10,}$')
    ALPHANUMERIC_PATTERN = re.compile(r'^[a-zA-Z0-9\s\-_]+$')
    
    @staticmethod
    def validate_file_upload(file: FileStorage) -> Dict[str, Any]:
        """
        Validate uploaded file for security and format.
        
        Args:
            file: Uploaded file object
            
        Returns:
            Validation result with file info
            
        Raises:
            ValidationError: If file validation fails
        """
        if not file or file.filename == '':
            raise ValidationError("No file provided")
        
        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > InputValidator.MAX_FILE_SIZE:
            raise ValidationError(f"File too large. Maximum size: {InputValidator.MAX_FILE_SIZE // (1024*1024)}MB")
        
        # Validate file extension
        filename = file.filename.lower()
        if not any(filename.endswith(ext) for ext in InputValidator.ALLOWED_EXTENSIONS):
            raise ValidationError(f"Invalid file type. Allowed: {', '.join(InputValidator.ALLOWED_EXTENSIONS)}")
        
        # Validate MIME type
        if hasattr(file, 'content_type') and file.content_type:
            if file.content_type not in InputValidator.ALLOWED_MIME_TYPES:
                logger.warning(f"Unexpected MIME type: {file.content_type}")
        
        return {
            'filename': file.filename,
            'size': file_size,
            'extension': next(ext for ext in InputValidator.ALLOWED_EXTENSIONS if filename.endswith(ext))
        }
    
    @staticmethod
    def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean DataFrame by handling common data issues.
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Cleaned DataFrame
        """
        # Make a copy to avoid modifying original
        cleaned_df = df.copy()
        
        # Clean numeric columns
        numeric_columns = ['BookingAmount', 'PersonCount']
        for col in numeric_columns:
            if col in cleaned_df.columns:
                # Remove common non-numeric characters
                cleaned_df[col] = cleaned_df[col].astype(str).str.replace(r'[^\d.-]', '', regex=True)
                # Handle empty strings
                cleaned_df[col] = cleaned_df[col].replace('', pd.NA)
        
        # Clean text columns
        text_columns = ['CustomerName', 'BookingStatus', 'Activity', 'PaymentMode']
        for col in text_columns:
            if col in cleaned_df.columns:
                # Strip whitespace and handle empty strings
                cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
                cleaned_df[col] = cleaned_df[col].replace('', pd.NA)
        
        # Log cleaning results
        logger.info(f"Data cleaning completed: {len(df)} -> {len(cleaned_df)} rows")
        
        return cleaned_df
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate DataFrame structure and content.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Validation result with data info
            
        Raises:
            ValidationError: If data validation fails
        """
        # Check dimensions
        if len(df) > InputValidator.MAX_ROWS:
            raise ValidationError(f"Too many rows. Maximum: {InputValidator.MAX_ROWS:,}")
        
        if len(df.columns) > InputValidator.MAX_COLUMNS:
            raise ValidationError(f"Too many columns. Maximum: {InputValidator.MAX_COLUMNS}")
        
        # Check required columns
        missing_columns = [col for col in InputValidator.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise ValidationError(f"Missing required columns: {missing_columns}")
        
        # Check for empty DataFrame
        if df.empty:
            raise ValidationError("DataFrame is empty")
        
        # Validate data types and content
        validation_errors = []
        
        # Validate CustomerName
        if 'CustomerName' in df.columns:
            invalid_names = df['CustomerName'].isna().sum()
            if invalid_names > 0:
                validation_errors.append(f"CustomerName has {invalid_names} null values")
        
        # Validate BookingAmount
        if 'BookingAmount' in df.columns:
            try:
                # Convert to numeric, coercing errors to NaN
                df['BookingAmount'] = pd.to_numeric(df['BookingAmount'], errors='coerce')
                invalid_amounts = df['BookingAmount'].isna().sum()
                total_amounts = len(df['BookingAmount'])
                
                # Allow up to 10% invalid values with a warning
                invalid_percentage = (invalid_amounts / total_amounts) * 100
                if invalid_amounts > 0:
                    if invalid_percentage > 10:
                        validation_errors.append(f"BookingAmount has {invalid_amounts} invalid numeric values ({invalid_percentage:.1f}% of data)")
                    else:
                        logger.warning(f"BookingAmount has {invalid_amounts} invalid values ({invalid_percentage:.1f}% of data) - proceeding with valid data")
            except Exception as e:
                validation_errors.append(f"BookingAmount validation failed: {str(e)}")
        
        # Validate PersonCount
        if 'PersonCount' in df.columns:
            try:
                df['PersonCount'] = pd.to_numeric(df['PersonCount'], errors='coerce')
                invalid_counts = df['PersonCount'].isna().sum()
                total_counts = len(df['PersonCount'])
                
                # Allow up to 10% invalid values with a warning
                invalid_percentage = (invalid_counts / total_counts) * 100
                if invalid_counts > 0:
                    if invalid_percentage > 10:
                        validation_errors.append(f"PersonCount has {invalid_counts} invalid numeric values ({invalid_percentage:.1f}% of data)")
                    else:
                        logger.warning(f"PersonCount has {invalid_counts} invalid values ({invalid_percentage:.1f}% of data) - proceeding with valid data")
            except Exception as e:
                validation_errors.append(f"PersonCount validation failed: {str(e)}")
        
        # Validate dates
        date_columns = ['BookedForDate', 'BookingTimeStamp']
        for col in date_columns:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    invalid_dates = df[col].isna().sum()
                    total_dates = len(df[col])
                    
                    # Allow up to 15% invalid dates with a warning
                    invalid_percentage = (invalid_dates / total_dates) * 100
                    if invalid_dates > 0:
                        if invalid_percentage > 15:
                            validation_errors.append(f"{col} has {invalid_dates} invalid date values ({invalid_percentage:.1f}% of data)")
                        else:
                            logger.warning(f"{col} has {invalid_dates} invalid values ({invalid_percentage:.1f}% of data) - proceeding with valid data")
                except Exception as e:
                    validation_errors.append(f"{col} validation failed: {str(e)}")
        
        if validation_errors:
            raise ValidationError(f"Data validation failed: {'; '.join(validation_errors)}")
        
        return {
            'rows': len(df),
            'columns': len(df.columns),
            'memory_usage': int(df.memory_usage(deep=True).sum()),
            'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()}
        }
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 255) -> str:
        """
        Sanitize string input to prevent injection attacks.
        
        Args:
            value: String to sanitize
            max_length: Maximum allowed length
            
        Returns:
            Sanitized string
        """
        if not isinstance(value, str):
            return str(value)
        
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', value)
        
        # Limit length
        sanitized = sanitized[:max_length]
        
        # Strip whitespace
        sanitized = sanitized.strip()
        
        return sanitized
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        if not email or not isinstance(email, str):
            return False
        return bool(InputValidator.EMAIL_PATTERN.match(email.strip()))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number format."""
        if not phone or not isinstance(phone, str):
            return False
        return bool(InputValidator.PHONE_PATTERN.match(phone.strip()))
    
    @staticmethod
    def validate_alphanumeric(value: str) -> bool:
        """Validate alphanumeric string."""
        if not value or not isinstance(value, str):
            return False
        return bool(InputValidator.ALPHANUMERIC_PATTERN.match(value.strip()))
    
    @staticmethod
    def validate_date_range(start_date: str, end_date: str) -> Dict[str, datetime]:
        """
        Validate and parse date range.
        
        Args:
            start_date: Start date string
            end_date: End date string
            
        Returns:
            Parsed date range
            
        Raises:
            ValidationError: If date validation fails
        """
        try:
            start = pd.to_datetime(start_date).to_pydatetime()
            end = pd.to_datetime(end_date).to_pydatetime()
            
            if start > end:
                raise ValidationError("Start date must be before end date")
            
            # Check if date range is reasonable (not more than 2 years)
            if (end - start).days > 730:
                raise ValidationError("Date range too large. Maximum: 2 years")
            
            return {'start_date': start, 'end_date': end}
            
        except Exception as e:
            raise ValidationError(f"Invalid date range: {str(e)}")
    
    @staticmethod
    def validate_pagination(page: int, per_page: int, max_per_page: int = 1000) -> Dict[str, int]:
        """
        Validate pagination parameters.
        
        Args:
            page: Page number (1-based)
            per_page: Items per page
            max_per_page: Maximum items per page
            
        Returns:
            Validated pagination parameters
            
        Raises:
            ValidationError: If pagination validation fails
        """
        if page < 1:
            raise ValidationError("Page number must be >= 1")
        
        if per_page < 1:
            raise ValidationError("Items per page must be >= 1")
        
        if per_page > max_per_page:
            raise ValidationError(f"Items per page exceeds maximum: {max_per_page}")
        
        return {
            'page': page,
            'per_page': min(per_page, max_per_page),
            'offset': (page - 1) * per_page
        }
    
    @staticmethod
    def validate_json_payload(data: Dict[str, Any], required_fields: List[str] = None) -> Dict[str, Any]:
        """
        Validate JSON payload structure and content.
        
        Args:
            data: JSON payload
            required_fields: List of required field names
            
        Returns:
            Validated payload
            
        Raises:
            ValidationError: If validation fails
        """
        if not isinstance(data, dict):
            raise ValidationError("Payload must be a JSON object")
        
        if required_fields:
            missing_fields = [field for field in required_fields if field not in data]
            if missing_fields:
                raise ValidationError(f"Missing required fields: {missing_fields}")
        
        # Sanitize string values
        sanitized_data = {}
        for key, value in data.items():
            if isinstance(value, str):
                sanitized_data[key] = InputValidator.sanitize_string(value)
            elif isinstance(value, dict):
                sanitized_data[key] = InputValidator.validate_json_payload(value)
            elif isinstance(value, list):
                sanitized_data[key] = [
                    InputValidator.sanitize_string(item) if isinstance(item, str) else item
                    for item in value
                ]
            else:
                sanitized_data[key] = value
        
        return sanitized_data


class SecurityValidator:
    """Security-focused validation utilities."""
    
    # SQL injection patterns
    SQL_INJECTION_PATTERNS = [
        r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
        r'(\b(OR|AND)\s+\d+\s*=\s*\d+)',
        r'(\b(OR|AND)\s+\w+\s*=\s*\w+)',
        r'(\'|\"|;|--|\/\*|\*\/)',
        r'(\bUNION\b.*\bSELECT\b)',
        r'(\bDROP\b.*\bTABLE\b)',
        r'(\bINSERT\b.*\bINTO\b)',
        r'(\bUPDATE\b.*\bSET\b)',
        r'(\bDELETE\b.*\bFROM\b)'
    ]
    
    # XSS patterns
    XSS_PATTERNS = [
        r'<script[^>]*>.*?</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe[^>]*>.*?</iframe>',
        r'<object[^>]*>.*?</object>',
        r'<embed[^>]*>.*?</embed>',
        r'<link[^>]*>.*?</link>',
        r'<meta[^>]*>.*?</meta>'
    ]
    
    @staticmethod
    def detect_sql_injection(value: str) -> bool:
        """Detect potential SQL injection attempts."""
        if not isinstance(value, str):
            return False
        
        value_upper = value.upper()
        for pattern in SecurityValidator.SQL_INJECTION_PATTERNS:
            if re.search(pattern, value_upper, re.IGNORECASE):
                return True
        return False
    
    @staticmethod
    def detect_xss(value: str) -> bool:
        """Detect potential XSS attempts."""
        if not isinstance(value, str):
            return False
        
        for pattern in SecurityValidator.XSS_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE | re.DOTALL):
                return True
        return False
    
    @staticmethod
    def sanitize_for_security(value: str) -> str:
        """Sanitize string to prevent security vulnerabilities."""
        if not isinstance(value, str):
            return str(value)
        
        # Remove potential SQL injection
        for pattern in SecurityValidator.SQL_INJECTION_PATTERNS:
            value = re.sub(pattern, '', value, flags=re.IGNORECASE)
        
        # Remove potential XSS
        for pattern in SecurityValidator.XSS_PATTERNS:
            value = re.sub(pattern, '', value, flags=re.IGNORECASE | re.DOTALL)
        
        # HTML encode special characters
        value = value.replace('<', '&lt;').replace('>', '&gt;')
        value = value.replace('"', '&quot;').replace("'", '&#x27;')
        value = value.replace('&', '&amp;')
        
        return value.strip()


# Global validator instances
input_validator = InputValidator()
security_validator = SecurityValidator()

"""
Comprehensive error handling and logging for production.
"""

import traceback
import sys
from typing import Dict, Any, Optional, Union
from datetime import datetime
from flask import request, jsonify, g
from werkzeug.exceptions import HTTPException

from .logging import logger
from .exceptions import (
    ValidationError, 
    DataProcessingError, 
    FileUploadError, 
    AIServiceError
)


class ErrorHandler:
    """Centralized error handling and logging."""
    
    def __init__(self):
        """Initialize error handler."""
        self.error_counts = {}
        self.error_history = []
        self.max_history = 1000
    
    def log_error(self, error: Exception, context: Dict[str, Any] = None) -> str:
        """
        Log error with context and return error ID.
        
        Args:
            error: Exception to log
            context: Additional context information
            
        Returns:
            Error ID for tracking
        """
        error_id = f"ERR_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{id(error)}"
        
        # Prepare context
        error_context = {
            'error_id': error_id,
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'request_info': self._get_request_info(),
            'user_info': self._get_user_info(),
            'context': context or {}
        }
        
        # Log based on error severity
        if isinstance(error, (ValidationError, FileUploadError)):
            logger.warning(f"Validation/Upload error {error_id}: {str(error)}", extra=error_context)
        elif isinstance(error, (DataProcessingError, AIServiceError)):
            logger.error(f"Service error {error_id}: {str(error)}", extra=error_context)
        else:
            logger.error(f"Unexpected error {error_id}: {str(error)}", extra=error_context)
        
        # Store in history
        self.error_history.append(error_context)
        if len(self.error_history) > self.max_history:
            self.error_history.pop(0)
        
        # Update error counts
        error_type = type(error).__name__
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
        
        return error_id
    
    def _get_request_info(self) -> Dict[str, Any]:
        """Get request information for error context."""
        try:
            return {
                'method': request.method,
                'url': request.url,
                'endpoint': request.endpoint,
                'remote_addr': request.remote_addr,
                'user_agent': request.headers.get('User-Agent'),
                'content_type': request.content_type,
                'content_length': request.content_length,
                'headers': dict(request.headers),
                'args': dict(request.args),
                'form': dict(request.form) if request.form else None,
                'json': request.get_json(silent=True)
            }
        except Exception:
            return {'error': 'Failed to get request info'}
    
    def _get_user_info(self) -> Dict[str, Any]:
        """Get user information for error context."""
        try:
            user_info = {}
            if hasattr(g, 'user_id'):
                user_info['user_id'] = g.user_id
            if hasattr(g, 'session_id'):
                user_info['session_id'] = g.session_id
            if hasattr(g, 'user_info'):
                user_info['user_info'] = g.user_info
            return user_info
        except Exception:
            return {'error': 'Failed to get user info'}
    
    def handle_validation_error(self, error: ValidationError) -> tuple:
        """Handle validation errors."""
        error_id = self.log_error(error, {'error_category': 'validation'})
        
        return jsonify({
            'error': 'Validation Error',
            'message': str(error),
            'error_id': error_id,
            'details': getattr(error, 'details', None),
            'status_code': getattr(error, 'status_code', 400)
        }), getattr(error, 'status_code', 400)
    
    def handle_data_processing_error(self, error: DataProcessingError) -> tuple:
        """Handle data processing errors."""
        error_id = self.log_error(error, {'error_category': 'data_processing'})
        
        return jsonify({
            'error': 'Data Processing Error',
            'message': str(error),
            'error_id': error_id,
            'details': getattr(error, 'details', None),
            'status_code': getattr(error, 'status_code', 422)
        }), getattr(error, 'status_code', 422)
    
    def handle_file_upload_error(self, error: FileUploadError) -> tuple:
        """Handle file upload errors."""
        error_id = self.log_error(error, {'error_category': 'file_upload'})
        
        return jsonify({
            'error': 'File Upload Error',
            'message': str(error),
            'error_id': error_id,
            'details': getattr(error, 'details', None),
            'status_code': getattr(error, 'status_code', 400)
        }), getattr(error, 'status_code', 400)
    
    def handle_ai_service_error(self, error: AIServiceError) -> tuple:
        """Handle AI service errors."""
        error_id = self.log_error(error, {'error_category': 'ai_service'})
        
        return jsonify({
            'error': 'AI Service Error',
            'message': str(error),
            'error_id': error_id,
            'details': getattr(error, 'details', None),
            'status_code': getattr(error, 'status_code', 500)
        }), getattr(error, 'status_code', 500)
    
    def handle_http_exception(self, error: HTTPException) -> tuple:
        """Handle HTTP exceptions."""
        error_id = self.log_error(error, {'error_category': 'http'})
        
        return jsonify({
            'error': error.name,
            'message': error.description,
            'error_id': error_id,
            'status_code': error.code
        }), error.code
    
    def handle_generic_error(self, error: Exception) -> tuple:
        """Handle generic errors."""
        error_id = self.log_error(error, {'error_category': 'generic'})
        
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred',
            'error_id': error_id,
            'status_code': 500
        }), 500
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics."""
        total_errors = sum(self.error_counts.values())
        
        return {
            'total_errors': total_errors,
            'error_counts': self.error_counts,
            'recent_errors': len([e for e in self.error_history 
                                if (datetime.now() - datetime.fromisoformat(e['timestamp'])).seconds < 3600]),
            'error_rate_per_hour': len([e for e in self.error_history 
                                      if (datetime.now() - datetime.fromisoformat(e['timestamp'])).seconds < 3600])
        }


class ProductionErrorHandler:
    """Production-specific error handling with security considerations."""
    
    def __init__(self):
        """Initialize production error handler."""
        self.error_handler = ErrorHandler()
        self.sensitive_patterns = [
            r'password',
            r'token',
            r'secret',
            r'key',
            r'auth',
            r'credential'
        ]
    
    def sanitize_error_message(self, message: str) -> str:
        """Sanitize error message to remove sensitive information."""
        import re
        
        sanitized = message
        for pattern in self.sensitive_patterns:
            sanitized = re.sub(pattern, '[REDACTED]', sanitized, flags=re.IGNORECASE)
        
        return sanitized
    
    def handle_error(self, error: Exception, context: Dict[str, Any] = None) -> tuple:
        """
        Handle error with production considerations.
        
        Args:
            error: Exception to handle
            context: Additional context
            
        Returns:
            Error response tuple
        """
        # Sanitize error message for production
        if hasattr(error, 'message'):
            error.message = self.sanitize_error_message(str(error.message))
        
        # Route to appropriate handler
        if isinstance(error, ValidationError):
            return self.error_handler.handle_validation_error(error)
        elif isinstance(error, DataProcessingError):
            return self.error_handler.handle_data_processing_error(error)
        elif isinstance(error, FileUploadError):
            return self.error_handler.handle_file_upload_error(error)
        elif isinstance(error, AIServiceError):
            return self.error_handler.handle_ai_service_error(error)
        elif isinstance(error, HTTPException):
            return self.error_handler.handle_http_exception(error)
        else:
            return self.error_handler.handle_generic_error(error)
    
    def create_error_response(self, 
                            error_type: str, 
                            message: str, 
                            status_code: int = 500,
                            error_id: str = None,
                            details: Dict[str, Any] = None) -> tuple:
        """
        Create standardized error response.
        
        Args:
            error_type: Type of error
            message: Error message
            status_code: HTTP status code
            error_id: Error ID for tracking
            details: Additional details
            
        Returns:
            Error response tuple
        """
        response_data = {
            'error': error_type,
            'message': self.sanitize_error_message(message),
            'status_code': status_code,
            'timestamp': datetime.now().isoformat()
        }
        
        if error_id:
            response_data['error_id'] = error_id
        
        if details:
            response_data['details'] = details
        
        return jsonify(response_data), status_code


# Global error handlers
error_handler = ErrorHandler()
production_error_handler = ProductionErrorHandler()


def register_error_handlers(app):
    """Register error handlers with Flask app."""
    
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(DataProcessingError)
    def handle_data_processing_error(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(FileUploadError)
    def handle_file_upload_error(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(AIServiceError)
    def handle_ai_service_error(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(Exception)
    def handle_generic_error(error):
        return production_error_handler.handle_error(error)
    
    @app.errorhandler(404)
    def handle_not_found(error):
        return production_error_handler.create_error_response(
            'Not Found',
            'The requested resource was not found',
            404
        )
    
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return production_error_handler.create_error_response(
            'Method Not Allowed',
            'The requested method is not allowed for this resource',
            405
        )
    
    @app.errorhandler(413)
    def handle_payload_too_large(error):
        return production_error_handler.create_error_response(
            'Payload Too Large',
            'The request payload is too large',
            413
        )
    
    @app.errorhandler(429)
    def handle_rate_limit_exceeded(error):
        return production_error_handler.create_error_response(
            'Rate Limit Exceeded',
            'Too many requests. Please try again later.',
            429
        )
    
    @app.errorhandler(500)
    def handle_internal_server_error(error):
        return production_error_handler.create_error_response(
            'Internal Server Error',
            'An unexpected error occurred',
            500
        )

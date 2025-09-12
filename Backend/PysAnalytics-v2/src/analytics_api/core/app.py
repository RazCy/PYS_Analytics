"""
Flask application factory for the Analytics API.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from .config import settings
from .logging import logger
from .exceptions import AnalyticsAPIException
from .error_handler import register_error_handlers
from .security import security_headers
from ..api.routes import api_bp


def create_app() -> Flask:
    """
    Create and configure the Flask application.
    
    Returns:
        Configured Flask application
    """
    app = Flask(__name__)
    
    # Configure app
    app.config.update({
        'DEBUG': settings.debug,
        'MAX_CONTENT_LENGTH': settings.max_file_size,
        'ALLOWED_EXTENSIONS': settings.allowed_extensions
    })
    
    # Configure CORS with comprehensive settings
    CORS(app, 
         origins=settings.cors_origins,
         methods=settings.cors_methods,
         allow_headers=settings.cors_allow_headers,
         supports_credentials=settings.cors_supports_credentials,
         max_age=settings.cors_max_age)
    
    # Middleware to handle common browser requests
    @app.before_request
    def handle_browser_requests():
        """Handle common browser requests that don't need processing."""
        if request.path in ['/favicon.ico', '/robots.txt', '/apple-touch-icon.png', '/apple-touch-icon-precomposed.png']:
            return '', 204
    
    # Register blueprints
    app.register_blueprint(api_bp)
    
    # Register production error handlers
    register_error_handlers(app)
    
    # Add security headers to all responses
    @app.after_request
    def add_security_headers(response):
        return security_headers.add_security_headers(response)
    
    # Error handlers
    @app.errorhandler(413)
    def handle_file_too_large(e):
        return {
            'error': 'File too large',
            'message': f'Maximum file size is {settings.max_file_size / (1024*1024):.1f}MB',
            'status_code': 413
        }, 413
    
    @app.errorhandler(AnalyticsAPIException)
    def handle_api_exception(e):
        return {
            'error': e.message,
            'details': e.details,
            'status_code': e.status_code
        }, e.status_code
    
    @app.errorhandler(404)
    def handle_not_found(e):
        # Don't log 404s as errors - they're usually just browser requests
        if request.path in ['/favicon.ico', '/robots.txt', '/apple-touch-icon.png', '/apple-touch-icon-precomposed.png']:
            return '', 204  # No Content for browser requests
        return {
            'error': 'Not Found',
            'message': 'The requested resource was not found',
            'status_code': 404
        }, 404
    
    @app.errorhandler(Exception)
    def handle_generic_exception(e):
        logger.error(f"Unhandled exception: {str(e)}")
        return {
            'error': 'Internal server error',
            'message': 'An unexpected error occurred',
            'status_code': 500
        }, 500
    
    # Health check endpoint
    @app.route('/')
    def index():
        return {
            'message': 'Analytics API',
            'version': '2.0.0',
            'status': 'running',
            'docs': '/api/docs'
        }
    
    # Favicon and common browser request handlers
    @app.route('/favicon.ico')
    def favicon():
        return '', 204  # No Content
    
    @app.route('/robots.txt')
    def robots():
        return '', 204  # No Content
    
    @app.route('/apple-touch-icon.png')
    def apple_touch_icon():
        return '', 204  # No Content
    
    @app.route('/apple-touch-icon-precomposed.png')
    def apple_touch_icon_precomposed():
        return '', 204  # No Content
    
    logger.info("Analytics API application created successfully")
    return app

"""
Flask application factory for the Analytics API.
"""

from flask import Flask
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from .config import settings
from .logging import logger
from .exceptions import AnalyticsAPIException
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
    
    # Configure CORS
    CORS(app, origins=settings.cors_origins)
    
    # Register blueprints
    app.register_blueprint(api_bp)
    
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
    
    logger.info("Analytics API application created successfully")
    return app

"""
Main entry point for the Analytics API.
"""

from .core.app import create_app
from .core.config import settings
from .core.logging import logger
from .utils.database import initialize_database

# Initialize database
logger.info("Initializing database...")
if initialize_database():
    logger.info("Database initialization successful")
else:
    logger.warning("Database initialization failed - continuing without database features")

# Create Flask app
app = create_app()

if __name__ == '__main__':
    logger.info(f"Starting Analytics API on {settings.host}:{settings.port}")
    app.run(
        host=settings.host,
        port=settings.port,
        debug=settings.debug
    )

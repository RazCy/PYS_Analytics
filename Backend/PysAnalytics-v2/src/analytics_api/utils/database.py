"""
Database utilities for table creation and initialization.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..core.config import settings
from ..core.logging import logger
from ..models.database import Base


def create_database_tables():
    """Create all database tables."""
    try:
        if settings.database_url:
            database_url = settings.database_url
        else:
            database_url = (
                f"mysql+pymysql://{settings.database_user}:{settings.database_password}"
                f"@{settings.database_host}:{settings.database_port}/{settings.database_name}"
            )
        
        engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=300)
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        logger.info("Database tables created successfully")
        return True
        
    except SQLAlchemyError as e:
        logger.error(f"Database error creating tables: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error creating tables: {str(e)}")
        return False


def check_database_connection():
    """Check if database connection is working."""
    try:
        if settings.database_url:
            database_url = settings.database_url
        else:
            database_url = (
                f"mysql+pymysql://{settings.database_user}:{settings.database_password}"
                f"@{settings.database_host}:{settings.database_port}/{settings.database_name}"
            )
        
        engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=300)
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            result.fetchone()
        
        logger.info("Database connection successful")
        return True
        
    except SQLAlchemyError as e:
        logger.error(f"Database connection failed: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error checking database: {str(e)}")
        return False


def initialize_database():
    """Initialize database with tables and basic data."""
    try:
        # Check connection first
        if not check_database_connection():
            return False
        
        # Create tables
        if not create_database_tables():
            return False
        
        logger.info("Database initialization completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        return False

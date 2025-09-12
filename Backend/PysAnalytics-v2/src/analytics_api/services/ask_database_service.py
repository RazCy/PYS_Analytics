"""
Database service for executing SQL queries in the ask API.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from ..core.config import settings
from ..core.logging import logger
from ..core.exceptions import AIServiceError


class AskDatabaseService:
    """Database service for ask API SQL execution."""
    
    def __init__(self):
        """Initialize the database service."""
        self.engine = self._create_engine()
    
    def _create_engine(self):
        """Create database engine."""
        try:
            if settings.testing_mode:
                # Use SQLite for testing
                database_url = f"sqlite:///{settings.sqlite_db_path}"
                logger.info(f"Using SQLite for testing: {database_url}")
            elif settings.database_url:
                database_url = settings.database_url
            else:
                # Construct MySQL connection string
                database_url = (
                    f"mysql+pymysql://{settings.database_user}:{settings.database_password}"
                    f"@{settings.database_host}:{settings.database_port}/{settings.database_name}"
                )
            
            if settings.testing_mode:
                # SQLite configuration
                engine = create_engine(
                    database_url,
                    echo=settings.debug,
                    connect_args={"check_same_thread": False}  # SQLite specific
                )
            else:
                # MySQL configuration
                engine = create_engine(
                    database_url,
                    pool_pre_ping=True,
                    pool_recycle=300,
                    echo=settings.debug
                )
            
            logger.info(f"Database engine created successfully for ask API (mode: {'testing' if settings.testing_mode else 'production'})")
            return engine
            
        except Exception as e:
            logger.error(f"Failed to create database engine: {str(e)}")
            raise AIServiceError(f"Database connection failed: {str(e)}")
    
    def execute_query(self, sql_query: str, vendor_id: str) -> List[Dict[str, Any]]:
        """
        Execute a SQL query with vendor_id parameter.
        
        Args:
            sql_query: SQL query to execute
            vendor_id: Vendor ID parameter
            
        Returns:
            List of dictionaries representing query results
            
        Raises:
            AIServiceError: If query execution fails
        """
        try:
            logger.info(f"Executing SQL query for vendor_id: {vendor_id}")
            logger.debug(f"SQL Query: {sql_query}")
            
            # Convert MySQL syntax to SQLite if in testing mode
            if settings.testing_mode:
                sql_query = self._convert_mysql_to_sqlite(sql_query)
                logger.debug(f"Converted SQLite query: {sql_query}")
            
            with self.engine.connect() as connection:
                # Execute the query with parameterized vendor_id
                if settings.testing_mode:
                    # For SQLite testing, we need to map vendor_id to vendor_name
                    # First, get the vendor name from the database
                    vendor_name = self._get_vendor_name_by_id(connection, vendor_id)
                    if not vendor_name:
                        logger.warning(f"No vendor found with ID: {vendor_id}")
                        return []
                    
                    logger.info(f"Executing SQLite query with vendor_name: {vendor_name}")
                    result = connection.execute(
                        text(sql_query),
                        {"vendor_name": vendor_name}
                    )
                else:
                    result = connection.execute(
                        text(sql_query),
                        {"vendor_id": vendor_id}
                    )
                
                # Convert result to list of dictionaries
                columns = result.keys()
                rows = result.fetchall()
                
                # Convert rows to dictionaries
                query_results = []
                for row in rows:
                    row_dict = {}
                    for i, column in enumerate(columns):
                        value = row[i]
                        # Convert any non-serializable objects to strings
                        if hasattr(value, 'isoformat'):  # datetime objects
                            value = value.isoformat()
                        elif hasattr(value, '__str__') and not isinstance(value, (str, int, float, bool, type(None))):
                            value = str(value)
                        row_dict[column] = value
                    query_results.append(row_dict)
                
                logger.info(f"Query executed successfully, returned {len(query_results)} rows")
                return query_results
                
        except SQLAlchemyError as e:
            logger.error(f"Database error during query execution: {str(e)}")
            raise AIServiceError(f"Database query failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error during query execution: {str(e)}")
            raise AIServiceError(f"Query execution failed: {str(e)}")
    
    def _convert_mysql_to_sqlite(self, sql_query: str) -> str:
        """
        Convert MySQL-specific syntax to SQLite-compatible syntax.
        
        Args:
            sql_query: MySQL query string
            
        Returns:
            SQLite-compatible query string
        """
        # Replace MySQL-specific functions with SQLite equivalents
        sql_query = sql_query.replace('NOW()', "datetime('now')")
        sql_query = sql_query.replace('CURDATE()', "date('now')")
        sql_query = sql_query.replace('CURTIME()', "time('now')")
        
        # Replace MySQL date functions
        sql_query = sql_query.replace('DATE(', 'date(')
        sql_query = sql_query.replace('YEAR(', 'strftime("%Y", ')
        sql_query = sql_query.replace('MONTH(', 'strftime("%m", ')
        sql_query = sql_query.replace('DAY(', 'strftime("%d", ')
        
        # Replace MySQL string functions
        sql_query = sql_query.replace('CONCAT(', '||')
        sql_query = sql_query.replace('LENGTH(', 'length(')
        sql_query = sql_query.replace('UPPER(', 'upper(')
        sql_query = sql_query.replace('LOWER(', 'lower(')
        
        # Replace MySQL aggregate functions
        sql_query = sql_query.replace('GROUP_CONCAT(', 'group_concat(')
        
        # Replace vendor_id parameter with actual vendor name for SQLite
        # In SQLite testing, we'll use VendorName instead of vendor_id
        if ':vendor_id' in sql_query:
            # This will be replaced with the actual vendor name in the execute_query method
            sql_query = sql_query.replace(':vendor_id', ':vendor_name')
        
        return sql_query
    
    def _get_vendor_name_by_id(self, connection, vendor_id: str) -> Optional[str]:
        """
        Get vendor name by vendor ID for SQLite testing mode.
        
        Args:
            connection: Database connection
            vendor_id: Vendor ID to look up
            
        Returns:
            Vendor name or None if not found
        """
        try:
            # For SQLite testing, we'll just return the first available vendor name
            # In a real implementation, you'd have a mapping table
            result = connection.execute(
                text("SELECT DISTINCT VendorName FROM BookingView WHERE VendorName IS NOT NULL LIMIT 1")
            )
            row = result.fetchone()
            if row:
                logger.info(f"Using vendor name '{row[0]}' for vendor_id '{vendor_id}' in SQLite testing mode")
                return row[0]
            else:
                logger.warning(f"No vendor names found in SQLite database")
                return None
        except Exception as e:
            logger.error(f"Failed to get vendor name for ID {vendor_id}: {str(e)}")
            return None
    
    def test_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
                logger.info("Database connection test successful")
                return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def get_table_info(self, table_name: str = "BookingView") -> Optional[Dict[str, Any]]:
        """
        Get information about a table.
        
        Args:
            table_name: Name of the table to inspect
            
        Returns:
            Dictionary with table information or None if not found
        """
        try:
            with self.engine.connect() as connection:
                # Get table structure
                result = connection.execute(text(f"DESCRIBE {table_name}"))
                columns = []
                for row in result:
                    columns.append({
                        'name': row[0],
                        'type': row[1],
                        'null': row[2],
                        'key': row[3],
                        'default': row[4],
                        'extra': row[5]
                    })
                
                return {
                    'table_name': table_name,
                    'columns': columns
                }
                
        except Exception as e:
            logger.error(f"Failed to get table info for {table_name}: {str(e)}")
            return None

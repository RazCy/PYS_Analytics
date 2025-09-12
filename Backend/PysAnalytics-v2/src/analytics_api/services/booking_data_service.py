"""
Database service for loading booking data from the database.
"""

import pandas as pd
from typing import Optional, Dict, Any, List
from sqlalchemy import create_engine, text
from ..core.config import settings
from ..core.logging import logger
from ..core.exceptions import DataProcessingError


class BookingDataService:
    """Service for loading booking data from database."""
    
    def __init__(self):
        """Initialize the booking data service."""
        self.engine = self._create_engine()
    
    def _create_engine(self):
        """Create database engine."""
        try:
            if settings.testing_mode:
                # Use SQLite for testing
                database_url = f"sqlite:///{settings.sqlite_db_path}"
                logger.info(f"Using SQLite for booking data: {database_url}")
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
                    connect_args={"check_same_thread": False}
                )
            else:
                # MySQL configuration
                engine = create_engine(
                    database_url,
                    pool_pre_ping=True,
                    pool_recycle=300,
                    echo=settings.debug
                )
            
            logger.info(f"Booking data engine created successfully (mode: {'testing' if settings.testing_mode else 'production'})")
            return engine
            
        except Exception as e:
            logger.error(f"Failed to create booking data engine: {str(e)}")
            raise DataProcessingError(f"Database connection failed: {str(e)}")
    
    def load_booking_data(self, vendor_id: Optional[str] = None) -> pd.DataFrame:
        """
        Load booking data from database.
        
        Args:
            vendor_id: Optional vendor ID to filter data. If None, loads all data.
            
        Returns:
            DataFrame with booking data
            
        Raises:
            DataProcessingError: If data loading fails
        """
        try:
            logger.info(f"Loading booking data for vendor_id: {vendor_id}")
            
            # Build query based on database type and vendor filtering
            if settings.testing_mode:
                # SQLite query - use VendorId for filtering
                if vendor_id:
                    query = """
                        SELECT * FROM BookingView 
                        WHERE VendorId = :vendor_id
                    """
                    params = {"vendor_id": vendor_id}
                else:
                    query = "SELECT * FROM BookingView"
                    params = {}
            else:
                # MySQL query - use vendor_id for filtering
                if vendor_id:
                    query = """
                        SELECT * FROM BookingView 
                        WHERE vendor_id = :vendor_id
                    """
                    params = {"vendor_id": vendor_id}
                else:
                    query = "SELECT * FROM BookingView"
                    params = {}
            
            logger.info(f"Executing query: {query}")
            logger.info(f"Parameters: {params}")
            
            # Execute query and load into DataFrame
            with self.engine.connect() as connection:
                df = pd.read_sql(query, connection, params=params)
            
            logger.info(f"Loaded {len(df)} rows from database")
            logger.info(f"DataFrame columns: {list(df.columns)}")
            logger.info(f"DataFrame shape: {df.shape}")
            
            if len(df) == 0:
                logger.warning("No data found in database")
                return pd.DataFrame()
            
            # Ensure proper data types
            df = self._ensure_data_types(df)
            
            logger.info(f"Data processing completed, final shape: {df.shape}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to load booking data: {str(e)}")
            raise DataProcessingError(f"Failed to load booking data: {str(e)}")
    
    def _ensure_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ensure proper data types for the DataFrame.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with proper data types
        """
        try:
            # Check if DataFrame is empty
            if df.empty:
                logger.info("DataFrame is empty, skipping data type conversion")
                return df
            
            # Convert date columns
            date_columns = ['BookedForDate', 'BookingTimeStamp', 'SlotStartTime', 'SlotEndTime']
            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            # Convert numeric columns
            numeric_columns = ['PersonCount', 'BookingAmount', 'SlotAmount', 'Week Nos']
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Convert string columns
            string_columns = ['CustomerName', 'BookingStatus', 'OfferCode', 'PaymentMode', 
                            'VendorName', 'SubActivity', 'Layout', 'Activity', 'Type', 
                            'blockComments', 'Status']
            for col in string_columns:
                if col in df.columns:
                    df[col] = df[col].astype(str)
            
            logger.info("Data types ensured successfully")
            return df
            
        except Exception as e:
            logger.error(f"Failed to ensure data types: {str(e)}")
            return df
    
    def get_available_vendors(self) -> List[Dict[str, Any]]:
        """
        Get list of available vendors from the database.
        
        Returns:
            List of vendor information dictionaries
        """
        try:
            if settings.testing_mode:
                # SQLite query - use VendorId and VendorName
                query = """
                    SELECT DISTINCT VendorId as vendor_id,
                           VendorName as vendor_name, 
                           COUNT(*) as booking_count
                    FROM BookingView 
                    WHERE VendorId IS NOT NULL
                    GROUP BY VendorId, VendorName
                    ORDER BY booking_count DESC
                """
            else:
                # MySQL query
                query = """
                    SELECT DISTINCT vendor_id as vendor_id,
                           vendor_name,
                           COUNT(*) as booking_count
                    FROM BookingView 
                    WHERE vendor_id IS NOT NULL
                    GROUP BY vendor_id, vendor_name
                    ORDER BY booking_count DESC
                """
            
            with self.engine.connect() as connection:
                result = connection.execute(text(query))
                columns = result.keys()
                rows = result.fetchall()
                
                vendors = []
                for row in rows:
                    vendor_dict = {}
                    for i, column in enumerate(columns):
                        vendor_dict[column] = row[i]
                    vendors.append(vendor_dict)
                
                logger.info(f"Found {len(vendors)} vendors")
                return vendors
                
        except Exception as e:
            logger.error(f"Failed to get available vendors: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            logger.info("Booking data database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Booking data database connection test failed: {str(e)}")
            return False
    
    def get_data_summary(self, vendor_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get summary statistics for the booking data.
        
        Args:
            vendor_id: Optional vendor ID to filter data
            
        Returns:
            Dictionary with data summary
        """
        try:
            df = self.load_booking_data(vendor_id)
            
            if len(df) == 0:
                return {
                    'total_rows': 0,
                    'date_range': None,
                    'vendors': [],
                    'columns': []
                }
            
            summary = {
                'total_rows': len(df),
                'columns': list(df.columns),
                'date_range': {
                    'start': df['BookingTimeStamp'].min().isoformat() if 'BookingTimeStamp' in df.columns else None,
                    'end': df['BookingTimeStamp'].max().isoformat() if 'BookingTimeStamp' in df.columns else None
                }
            }
            
            if settings.testing_mode:
                summary['vendors'] = df['VendorId'].unique().tolist() if 'VendorId' in df.columns else []
            else:
                summary['vendors'] = df['vendor_id'].unique().tolist() if 'vendor_id' in df.columns else []
            
            logger.info(f"Data summary generated: {summary['total_rows']} rows")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to get data summary: {str(e)}")
            return {
                'total_rows': 0,
                'date_range': None,
                'vendors': [],
                'columns': []
            }

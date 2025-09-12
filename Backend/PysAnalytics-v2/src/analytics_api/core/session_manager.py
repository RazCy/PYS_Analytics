"""
Session management for customer data isolation.
"""

import pandas as pd
from typing import Dict, Optional, Any, List
from datetime import datetime, timedelta
import threading
import uuid

from .logging import logger
from ..services.booking_data_service import BookingDataService


class SessionManager:
    """Manages customer sessions and their associated data."""
    
    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._session_timeout = timedelta(hours=24)  # 24 hours session timeout
        self._booking_data_service = BookingDataService()
    
    def create_session(self, user_id: str, user_email: str = None) -> str:
        """
        Create a new session for a user.
        
        Args:
            user_id: Unique user identifier (primary key)
            user_email: User email (optional)
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        
        with self._lock:
            self._sessions[session_id] = {
                'user_id': user_id,
                'user_email': user_email,
                'created_at': datetime.now(),
                'last_accessed': datetime.now(),
                'data': None,
                'upload_info': None
            }
        
        logger.info(f"Created session {session_id} for user {user_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data by session ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found/expired
        """
        with self._lock:
            if session_id not in self._sessions:
                return None
            
            session = self._sessions[session_id]
            logger.info(f"Session {session_id} details {session['last_accessed']}")
            # Check if session is expired
            if datetime.now() - session['last_accessed'] > self._session_timeout:
                del self._sessions[session_id]
                logger.info(f"Session {session_id} expired and removed")
                return None
            
            # Update last accessed time
            session['last_accessed'] = datetime.now()
            
            return session
    
    def update_session_data(self, session_id: str, data: pd.DataFrame, upload_info: Dict[str, Any] = None):
        """
        Update session with new data.
        
        Args:
            session_id: Session identifier
            data: Uploaded data
            upload_info: Upload metadata
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id]['data'] = data
                self._sessions[session_id]['upload_info'] = upload_info
                self._sessions[session_id]['last_accessed'] = datetime.now()
                logger.info(f"Updated session {session_id} with {len(data)} rows of data")
            else:
                logger.warning(f"Attempted to update non-existent session {session_id}")
    
    def get_session_data(self, session_id: str) -> Optional[pd.DataFrame]:
        """
        Get data for a specific session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found/expired
        """
        session = self.get_session(session_id)
        if session:
            return session.get('data')
        return None
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session information (without data).
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session info or None if not found/expired
        """
        session = self.get_session(session_id)
        if session:
            return {
                'user_id': session['user_id'],
                'user_email': session['user_email'],
                'created_at': session['created_at'],
                'last_accessed': session['last_accessed'],
                'has_data': session['data'] is not None,
                'upload_info': session['upload_info']
            }
        return None
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                logger.info(f"Deleted session {session_id}")
                return True
            return False
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions."""
        current_time = datetime.now()
        expired_sessions = []
        
        with self._lock:
            for session_id, session in self._sessions.items():
                if current_time - session['last_accessed'] > self._session_timeout:
                    expired_sessions.append(session_id)
            
            for session_id in expired_sessions:
                del self._sessions[session_id]
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
    
    def get_session_statistics(self) -> Dict[str, Any]:
        """Get session statistics for monitoring."""
        with self._lock:
            current_time = datetime.now()
            total_sessions = len(self._sessions)
            
            # Count sessions by age
            recent_sessions = 0
            old_sessions = 0
            
            for session in self._sessions.values():
                age = current_time - session['last_accessed']
                if age < timedelta(hours=1):
                    recent_sessions += 1
                elif age > timedelta(hours=12):
                    old_sessions += 1
            
            return {
                'total_sessions': total_sessions,
                'recent_sessions': recent_sessions,
                'old_sessions': old_sessions,
                'session_timeout_hours': self._session_timeout.total_seconds() / 3600
            }
    
    def get_session_count(self) -> int:
        """Get total number of active sessions."""
        with self._lock:
            return len(self._sessions)
    
    def get_user_sessions(self, user_id: str) -> list:
        """
        Get all sessions for a specific user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of session IDs for the user
        """
        with self._lock:
            user_sessions = []
            for session_id, session in self._sessions.items():
                if session['user_id'] == user_id:
                    user_sessions.append(session_id)
            return user_sessions
    
    def load_data_from_database(self, session_id: str, vendor_id: Optional[str] = None) -> bool:
        """
        Load data from database for a session.
        
        Args:
            session_id: Session ID
            vendor_id: Optional vendor ID to filter data
            
        Returns:
            True if data loaded successfully, False otherwise
        """
        try:
            with self._lock:
                if session_id not in self._sessions:
                    logger.warning(f"Session {session_id} not found")
                    return False
                
                # Load data from database
                df = self._booking_data_service.load_booking_data(vendor_id)
                
                # Check if DataFrame is valid and not empty
                if df is None or (hasattr(df, 'empty') and df.empty):
                    logger.warning(f"No data found for vendor_id: {vendor_id}")
                    return False
                
                # Ensure we have a valid DataFrame
                if not isinstance(df, pd.DataFrame):
                    logger.error(f"Invalid data type returned: {type(df)}")
                    return False
                
                # Preprocess data before storing (same as CSV upload workflow)
                from ..services.data_analyzer import DataAnalyzer
                data_analyzer = DataAnalyzer()
                
                try:
                    processed_df = data_analyzer.preprocess_data(df)
                    logger.info(f"Data preprocessing completed: {len(processed_df)} rows")
                except Exception as e:
                    logger.warning(f"Data preprocessing failed, using raw data: {str(e)}")
                    processed_df = df
                
                # Update session with processed database data
                self._sessions[session_id]['data'] = processed_df
                self._sessions[session_id]['last_accessed'] = datetime.now()
                self._sessions[session_id]['data_source'] = 'database'
                self._sessions[session_id]['vendor_id'] = vendor_id
                
                # Create upload info for compatibility
                upload_info = {
                    'filename': f'database_vendor_{vendor_id}' if vendor_id else 'database_all',
                    'upload_time': datetime.now().isoformat(),
                    'rows_count': len(processed_df),
                    'columns': list(processed_df.columns),
                    'data_source': 'database'
                }
                self._sessions[session_id]['upload_info'] = upload_info
                
                logger.info(f"Loaded and processed {len(processed_df)} rows from database for session {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to load data from database for session {session_id}: {str(e)}")
            return False
    
    def get_available_vendors(self) -> List[Dict[str, Any]]:
        """
        Get list of available vendors from database.
        
        Returns:
            List of vendor information dictionaries
        """
        try:
            return self._booking_data_service.get_available_vendors()
        except Exception as e:
            logger.error(f"Failed to get available vendors: {str(e)}")
            return []
    
    def get_data_summary(self, vendor_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get summary statistics for the booking data.
        
        Args:
            vendor_id: Optional vendor ID to filter data
            
        Returns:
            Dictionary with data summary
        """
        try:
            return self._booking_data_service.get_data_summary(vendor_id)
        except Exception as e:
            logger.error(f"Failed to get data summary: {str(e)}")
            return {
                'total_rows': 0,
                'date_range': None,
                'vendors': [],
                'columns': []
            }


# Global session manager instance
session_manager = SessionManager()

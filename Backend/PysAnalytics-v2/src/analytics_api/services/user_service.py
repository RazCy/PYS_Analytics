"""
User service for database token validation and user management.
"""

import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from sqlalchemy import create_engine, and_, or_
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
import time
from threading import Lock

from ..core.exceptions import AIServiceError, ValidationError
from ..core.logging import logger
from ..core.config import settings
from ..models.database import MobAppToken, User, AuditLog


class UserService:
    """Service for user authentication and token validation."""
    
    def __init__(self):
        self.engine = self._create_engine()
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.user_service_url = settings.user_service_url
        self.timeout = settings.user_service_timeout
        
        # Simple in-memory cache for user data
        self._user_cache = {}
        self._cache_lock = Lock()
        self._cache_ttl = 300  # 5 minutes cache TTL
    
    def _create_engine(self):
        """Create database engine."""
        try:
            if settings.database_url:
                database_url = settings.database_url
            else:
                database_url = (
                    f"mysql+pymysql://{settings.database_user}:{settings.database_password}"
                    f"@{settings.database_host}:{settings.database_port}/{settings.database_name}"
                )
            
            engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=300)
            logger.info("Database engine created successfully")
            return engine
            
        except Exception as e:
            logger.error(f"Failed to create database engine: {str(e)}")
            raise AIServiceError(f"Database connection failed: {str(e)}")
    
    def get_db_session(self) -> Session:
        """Get database session."""
        return self.SessionLocal()
    
    def _get_cached_user(self, token: str) -> Optional[Dict[str, Any]]:
        """Get user data from cache if valid."""
        with self._cache_lock:
            if token in self._user_cache:
                cached_data, timestamp = self._user_cache[token]
                if time.time() - timestamp < self._cache_ttl:
                    logger.debug(f"User data found in cache for token: {token[:20]}...")
                    return cached_data
                else:
                    # Cache expired, remove it
                    del self._user_cache[token]
                    logger.debug(f"Cache expired for token: {token[:20]}...")
            return None
    
    def _cache_user_data(self, token: str, user_data: Dict[str, Any]) -> None:
        """Cache user data with timestamp."""
        with self._cache_lock:
            self._user_cache[token] = (user_data, time.time())
            logger.debug(f"Cached user data for token: {token[:20]}...")
    
    def _clear_user_cache(self, token: str = None) -> None:
        """Clear user cache for specific token or all tokens."""
        with self._cache_lock:
            if token:
                self._user_cache.pop(token, None)
                logger.debug(f"Cleared cache for token: {token[:20]}...")
            else:
                self._user_cache.clear()
                logger.debug("Cleared all user cache")
    
    def get_token_details(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Get token details from database by token string.
        This matches the Java implementation: userService.getTokenDetails(jwt)
        
        Args:
            token: JWT token string
            
        Returns:
            Token details dictionary or None if not found
        """
        db = self.get_db_session()
        try:
            # Query the mobAppTokens table by mobToken
            token_record = db.query(MobAppToken).filter(
                MobAppToken.mobToken == token
            ).first()
            
            if token_record:
                logger.debug(f"Found token details: {token_record.userName}")
                return {
                    'tokenId': token_record.tokenId,
                    'userId': str(token_record.userId),
                    'userName': token_record.userName,
                    'mobToken': token_record.mobToken,
                    'createdTime': token_record.createdTime,
                    'expiryTime': token_record.expiryTime,
                    'notificationId': token_record.notificationId
                }
            else:
                logger.warning(f"Token not found in database: {token[:20]}...")
                return None
                
        except SQLAlchemyError as e:
            logger.error(f"Database error getting token details: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting token details: {str(e)}")
            return None
        finally:
            db.close()
    
   
    def validate_token_with_user_service(self, token: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Validate token using external user service and get current user data.
        
        Args:
            token: JWT token string
            user_id: User ID
            
        Returns:
            Tuple of (is_valid, user_data)
        """
        if not self.user_service_url:
            logger.debug("User service URL not configured, skipping external validation")
            return True, None
        
        # Check cache first
        cached_user = self._get_cached_user(token)
        if cached_user:
            logger.debug("Using cached user data")
            return True, cached_user
        
        try:
            # Call external user service with X-Auth-Token header
            headers = {
                'X-Auth-Token': token,
                'Content-Type': 'application/json'
            }
            
            logger.debug(f"Calling user service: {self.user_service_url}/getCurrentUser")
            response = requests.get(
                f"{self.user_service_url}/getCurrentUser",
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                user_data = response.json()
                logger.info(f"Successfully validated token and retrieved user data for user: {user_data.get('name', 'Unknown')}")
                
                # Cache the user data
                self._cache_user_data(token, user_data)
                
                return True, user_data
            else:
                # Propagate the exact error from the external API
                logger.warning(f"User service returned status {response.status_code}: {response.text}")
                
                # Try to get error details from response
                try:
                    error_data = response.json()
                    error_message = error_data.get('message', error_data.get('error', f'User service error: {response.status_code}'))
                except:
                    error_message = f'User service error: {response.status_code} - {response.text}'
                
                # Raise an exception with the same status code
                from ..core.exceptions import AIServiceError
                raise AIServiceError(
                    error_message, 
                    details={
                        "error_type": "user_service_error",
                        "status_code": response.status_code,
                        "response_text": response.text
                    }
                )
                
        except requests.exceptions.RequestException as e:
            logger.error(f"User service request failed: {str(e)}")
            # Don't fall back - raise the error to fail authentication
            from ..core.exceptions import AIServiceError
            raise AIServiceError(
                f"User service request failed: {str(e)}",
                details={
                    "error_type": "user_service_connection_error",
                    "status_code": 503,
                    "error": str(e)
                }
            )
        except Exception as e:
            logger.error(f"Unexpected error with user service: {str(e)}")
            # Don't fall back - raise the error to fail authentication
            from ..core.exceptions import AIServiceError
            raise AIServiceError(
                f"Unexpected user service error: {str(e)}",
                details={
                    "error_type": "user_service_error",
                    "status_code": 500,
                    "error": str(e)
                }
            )
    
   

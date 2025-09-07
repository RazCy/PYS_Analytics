"""
JWT service for token parsing, validation, and customer ID extraction.
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from ..core.exceptions import AIServiceError
from ..core.logging import logger
from ..core.config import settings
from ..core.constants import INVALID_TOKEN_ERROR, TEST_TOKEN, MOCK_USER_ID, MOCK_USERNAME, MOCK_USER_EMAIL
from ..services.user_service import UserService
from ..utils.jwt_utils import JWTUtils


class JWTService:
    """Service for JWT token handling and validation."""
    
    def __init__(self):
        self.secret_key = settings.jwt_secret_key
        self.algorithm = settings.jwt_algorithm
        self.expiration_hours = settings.jwt_expiration_hours
        self.expiration_ms = settings.jwt_expiration_ms
        self._user_service = None
    
    @property
    def user_service(self) -> UserService:
        """Lazy initialization of user service."""
        if self._user_service is None:
            self._user_service = UserService()
        return self._user_service
    
    def _create_invalid_token_error(self) -> AIServiceError:
        """Create a standardized invalid token error."""
        return AIServiceError("Invalid token", details=INVALID_TOKEN_ERROR)
    
    def _get_mock_token_data(self) -> Dict[str, Any]:
        """Get mock data for test token."""
        return JWTUtils.create_mock_token_data(expiration_ms=self.expiration_ms)
    
    def _get_token_details_from_database(self, token: str) -> Optional[Dict[str, Any]]:
        """Get token details from database."""
        try:
            token_details = self.user_service.get_token_details(token)
            if not token_details:
                logger.warning("Token not found in database")
                raise self._create_invalid_token_error()
            return token_details
        except ImportError:
            logger.warning("UserService not available, falling back to static secret key")
            return None
    
    def _generate_dynamic_secret(self, username: str) -> str:
        """Generate dynamic secret key based on username."""
        return self.secret_key.replace('username', username)
    
    def _parse_token_with_database_validation(self, token: str) -> Dict[str, Any]:
        """Parse token with full database validation (Java equivalent)."""
        # Get token details from database
        token_details = self._get_token_details_from_database(token)
        if not token_details:
            # Fallback to static secret if database not available
            return self._parse_token_with_static_secret(token)
        
        username = token_details.get('userName')
        logger.info(f"Found token details for username: {username}")
        
        # Generate dynamic secret key
        dynamic_secret = self._generate_dynamic_secret(username)
        logger.info(f"Generated dynamic secret key: {dynamic_secret}")
        
        # Convert secret to bytes
        secret_bytes = JWTUtils.convert_secret_to_bytes(dynamic_secret)
        logger.info(f"Converted secret to bytes: {len(secret_bytes)} bytes")
        
        # Decode JWT token
        logger.info(f"Attempting to decode JWT with secret bytes: {secret_bytes[:20]}...")
        logger.info(f"Token to decode: {token[:50]}...")
        
        payload = JWTUtils.decode_jwt_safe(token, secret_bytes)
        logger.info(f"JWT decoded successfully: {payload}")
        
        # Validate claims
        expected_token_id = token_details.get('tokenId')
        expected_subject = token_details.get('userName')
        
        if not JWTUtils.validate_claims(payload, expected_token_id, expected_subject):
            raise self._create_invalid_token_error()
        
        logger.info(f"Successfully parsed JWT token for user: {username}")
        logger.debug(f"Token payload: {payload}")
        return payload
    
    def _parse_token_with_static_secret(self, token: str) -> Dict[str, Any]:
        """Parse token with static secret key (fallback)."""
        logger.info("Using static secret key for token parsing")
        payload = JWTUtils.decode_jwt_safe(token, self.secret_key)
        logger.info(f"Successfully parsed JWT token with static secret")
        return payload
    
    def parse_token(self, token: str) -> Dict[str, Any]:
        """
        Parse and decode JWT token using dynamic secret key.
        This matches the Java implementation: Jwts.parser().setSigningKey(signingKey).parseClaimsJws(jwt).getBody()
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded token payload (claims)
            
        Raises:
            AIServiceError: If token parsing fails
        """
        try:
            # Handle test token
            if token == TEST_TOKEN:
                logger.info("Using test token - returning mock user data")
                return self._get_mock_token_data()
            
            logger.debug(f"Parsing JWT token (length: {len(token)})")
            
            # Parse with database validation
            return self._parse_token_with_database_validation(token)
            
        except AIServiceError:
            # Re-raise AIServiceError as-is (already has proper error details)
            raise
        except Exception as e:
            logger.error(f"Unexpected error parsing JWT token: {str(e)}")
            raise self._create_invalid_token_error()
    
    def get_token_info(self, token: str) -> Dict[str, Any]:
        """Get token information without full validation."""
        return JWTUtils.get_token_info(token)
    
    def is_token_expired(self, token: str) -> bool:
        """Check if token is expired without full validation."""
        return JWTUtils.is_token_expired(token)
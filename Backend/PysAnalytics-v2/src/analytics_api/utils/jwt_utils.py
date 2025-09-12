"""
JWT utility functions for common operations.
"""

import jwt
import base64
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Union
from jwt.exceptions import DecodeError, ExpiredSignatureError, InvalidTokenError, PyJWTError

from ..core.logging import logger


class JWTUtils:
    """Utility class for common JWT operations."""
    
    # Standard JWT algorithms
    SUPPORTED_ALGORITHMS = ["HS256", "HS512", "RS256", "RS512", "ES256", "ES512"]
    
    # Default JWT options
    DEFAULT_OPTIONS = {"verify_exp": True}
    
    @staticmethod
    def create_mock_token_data(user_id: str = '12345', username: str = 'testuser', 
                              user_email: str = 'test@example.com', 
                              vendor_id: str = 'vendor_12345',
                              expiration_ms: int = 30000) -> Dict[str, Any]:
        """Create mock token data for testing."""
        return {
            'user_id': user_id,
            'username': username,
            'user_email': user_email,
            'vendorId': vendor_id,  # Add vendorId for session management
            'iat': int(datetime.utcnow().timestamp()),
            'exp': int((datetime.utcnow() + timedelta(milliseconds=expiration_ms)).timestamp()),
            'ROLE_VENDOR': 'Available',  # Add required role for testing
            'ROLE_PROVIDER': 'Available'  # Add additional role for testing
        }
    
    @staticmethod
    def extract_claims(payload: Dict[str, Any]) -> tuple[Optional[str], Optional[str]]:
        """Extract token ID and subject from JWT payload."""
        token_id = payload.get('jti') or payload.get('tokenId')
        subject = payload.get('sub') or payload.get('userName')
        return token_id, subject
    
    @staticmethod
    def convert_secret_to_bytes(secret: str) -> bytes:
        """Convert secret string to bytes, trying different encoding methods."""
        try:
            # Try direct base64 decode (Java: DatatypeConverter.parseBase64Binary)
            return base64.b64decode(secret)
        except Exception as e:
            logger.warning(f"Base64 decode failed, trying encode then decode: {e}")
            try:
                # If not base64, encode first then decode
                encoded_secret = base64.b64encode(secret.encode()).decode()
                return base64.b64decode(encoded_secret)
            except Exception as e2:
                logger.warning(f"Base64 encode/decode failed, using raw secret: {e2}")
                return secret.encode()
    
    @staticmethod
    def decode_jwt_safe(token: str, secret: Union[str, bytes], 
                       algorithms: list = None, options: dict = None) -> Dict[str, Any]:
        """Safely decode JWT token with fallback mechanisms."""
        algorithms = algorithms or JWTUtils.SUPPORTED_ALGORITHMS
        options = options or JWTUtils.DEFAULT_OPTIONS
        
        try:
            return jwt.decode(token, secret, algorithms=algorithms, options=options)
        except jwt.InvalidTokenError as e:
            logger.error(f"JWT decode failed: {e}")
            
            # Try with string secret as fallback if secret was bytes
            if isinstance(secret, bytes):
                try:
                    return jwt.decode(token, secret.decode(), algorithms=algorithms, options=options)
                except Exception as e2:
                    logger.error(f"String secret fallback also failed: {e2}")
            
            raise e  # Re-raise original error
    
    @staticmethod
    def validate_claims(payload: Dict[str, Any], expected_token_id: str, 
                       expected_subject: str) -> bool:
        """Validate JWT claims against expected values."""
        token_id, subject = JWTUtils.extract_claims(payload)
        
        is_valid = (token_id == expected_token_id and subject == expected_subject)
        
        if not is_valid:
            logger.warning(f"Claims validation failed: tokenId={token_id}, subject={subject}")
        
        return is_valid
    
    @staticmethod
    def get_token_info(token: str) -> Dict[str, Any]:
        """Get token information without verification."""
        try:
            # Decode without verification to get payload
            payload = jwt.decode(token, options={"verify_signature": False})
            
            # Get header
            header = jwt.get_unverified_header(token)
            
            # Calculate expiration info
            exp_timestamp = payload.get('exp', 0)
            exp_datetime = datetime.fromtimestamp(exp_timestamp)
            time_until_expiry = exp_datetime - datetime.utcnow()
            
            return {
                'header': header,
                'payload': payload,
                'expires_at': exp_datetime.isoformat(),
                'time_until_expiry_seconds': int(time_until_expiry.total_seconds()),
                'is_expired': time_until_expiry.total_seconds() <= 0
            }
        except Exception as e:
            logger.error(f"Error getting token info: {e}")
            return {}
    
    @staticmethod
    def is_token_expired(token: str) -> bool:
        """Check if token is expired without full validation."""
        try:
            payload = jwt.decode(token, options={"verify_signature": False})
            exp_timestamp = payload.get('exp', 0)
            return datetime.utcnow().timestamp() > exp_timestamp
        except Exception:
            return True  # Consider invalid tokens as expired

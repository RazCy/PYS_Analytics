"""
Authentication middleware and decorators for JWT token validation.
"""

from functools import wraps
from flask import request, jsonify, g
from typing import Optional, Dict, Any

from .exceptions import ValidationError, AIServiceError
from .logging import logger
from .constants import (
    AUTHENTICATION_REQUIRED_ERROR, INVALID_TOKEN_RESPONSE, 
    X_AUTH_TOKEN_HEADER, AUTHORIZATION_HEADER, BEARER_PREFIX, 
    TOKEN_QUERY_PARAM, LOG_TOKEN_FOUND, LOG_NO_TOKEN_FOUND,
    LOG_AUTHENTICATION_FAILED, LOG_OPTIONAL_AUTH_FAILED, LOG_UNEXPECTED_ERROR,
    REQUIRED_ROLE, ROLE_ACCESS_DENIED_ERROR, LOG_ROLE_ACCESS_DENIED
)
from ..services.jwt_service import JWTService
from ..services.user_service import UserService
from .session_manager import session_manager


def handle_cors_options(f):
    """
    Universal middleware to handle OPTIONS requests for CORS preflight.
    This decorator should be applied to all API endpoints to automatically
    handle OPTIONS requests without requiring authentication.
    
    Flask-CORS handles the actual CORS headers, this just ensures OPTIONS
    requests bypass authentication and other logic.
    
    Usage:
        @api_bp.route('/endpoint', methods=['GET', 'POST', 'OPTIONS'])
        @handle_cors_options
        @require_auth  # or other auth decorators
        def endpoint():
            # Your endpoint logic here
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Handle OPTIONS request (CORS preflight) - skip all other logic
        if request.method == "OPTIONS":
            # Flask-CORS will automatically add CORS headers
            return '', 200
        
        # For all other methods, proceed with normal execution
        return f(*args, **kwargs)
    return decorated_function


class AuthMiddleware:
    """Authentication middleware for JWT token validation."""
    
    def __init__(self):
        self.jwt_service = JWTService()
        self.user_service = UserService()
    
    def get_token_from_request(self) -> Optional[str]:
        """
        Extract JWT token from request headers.
        Prioritizes X-Auth-Token header as specified.
        
        Returns:
            JWT token string or None
        """
        # Try X-Auth-Token header first (primary method)
        custom_token = request.headers.get(X_AUTH_TOKEN_HEADER)
        if custom_token:
            logger.debug(LOG_TOKEN_FOUND.format(X_AUTH_TOKEN_HEADER, custom_token[:20]))
            return custom_token
        
        # Try Authorization header as fallback
        auth_header = request.headers.get(AUTHORIZATION_HEADER)
        if auth_header and auth_header.startswith(BEARER_PREFIX):
            logger.debug(LOG_TOKEN_FOUND.format(AUTHORIZATION_HEADER, auth_header[:20]))
            return auth_header[len(BEARER_PREFIX):]
        
        # Try query parameter (less secure, for testing only)
        query_token = request.args.get(TOKEN_QUERY_PARAM)
        if query_token:
            logger.debug(LOG_TOKEN_FOUND.format(TOKEN_QUERY_PARAM, query_token[:20]))
            return query_token
        
        logger.debug(LOG_NO_TOKEN_FOUND)
        return None
    
    def validate_token(self, token: str) -> Dict[str, Any]:
        """
        Validate JWT token and return user information.
        
        Args:
            token: JWT token string
            
        Returns:
            Dictionary containing user information and token details
        """
        try:
            # Parse JWT token
            payload = self.jwt_service.parse_token(token)
            
            # Check role permissions
            if not self._check_role_permission(payload):
                user_id = payload.get('sub', 'unknown')
                logger.warning(LOG_ROLE_ACCESS_DENIED.format(user_id, REQUIRED_ROLE))
                raise AIServiceError("Access denied", details={
                    "error_type": "insufficient_permissions",
                    "status_code": 403,
                    "message": f"Insufficient permissions. {REQUIRED_ROLE} required."
                })
            
            return payload
            
        except (ValidationError, AIServiceError) as e:
            # Log failed authentication
            self._log_authentication_failure(e)
            raise
        except Exception as e:
            logger.error(f"Unexpected error in token validation: {str(e)}")
            raise AIServiceError("Authentication failed")
    
    def _log_authentication_failure(self, error: Exception) -> None:
        """Log authentication failure for security monitoring."""
        # TODO: Uncomment when database is configured
        # user_id = getattr(g, 'user_id', 'unknown')
        # self.user_service.log_authentication_event(
        #     user_id=user_id,
        #     action="token_validation",
        #     status="failure",
        #     ip_address=request.remote_addr,
        #     user_agent=request.headers.get('User-Agent'),
        #     error_message=str(error),
        #     metadata={
        #         'endpoint': request.endpoint,
        #         'method': request.method
        #     }
        # )
        pass
    
    def _extract_roles_from_payload(self, payload: Dict[str, Any]) -> list:
        """Extract roles from JWT payload."""
        roles = []
        
        # Check for roles array
        if 'roles' in payload and isinstance(payload['roles'], list):
            roles.extend(payload['roles'])
        
        # Check for individual role claims (like ROLE_PROVIDER, ROLE_VENDOR)
        for key, value in payload.items():
            if key.startswith('ROLE_') and value == 'Available':
                roles.append(key)
        
        return roles
    
    def _check_role_permission(self, payload: Dict[str, Any]) -> bool:
        """Check if user has the required role."""
        user_roles = self._extract_roles_from_payload(payload)
        return REQUIRED_ROLE in user_roles


# Global auth middleware instance
auth_middleware = AuthMiddleware()


def _handle_authentication_error(error: Exception, context: str = "authentication") -> tuple:
    """Handle authentication errors with consistent response format."""
    if isinstance(error, AIServiceError) and error.details:
        # Check if it's a role-based access denial
        if error.details.get("error_type") == "insufficient_permissions":
            logger.warning(f"Access denied: {str(error)}")
            return jsonify(ROLE_ACCESS_DENIED_ERROR), 403
        else:
            logger.warning(LOG_AUTHENTICATION_FAILED.format(str(error)))
            return jsonify(INVALID_TOKEN_RESPONSE), 401
    elif isinstance(error, (ValidationError, AIServiceError)):
        logger.warning(LOG_AUTHENTICATION_FAILED.format(str(error)))
        return jsonify(INVALID_TOKEN_RESPONSE), 401
    else:
        logger.error(LOG_UNEXPECTED_ERROR.format(context, str(error)))
        return jsonify(INVALID_TOKEN_RESPONSE), 401


def _store_user_context(user_info: Dict[str, Any]) -> None:
    """Store user information in Flask g object."""
    g.user_info = user_info
    # Extract user ID from various possible fields in JWT payload
    g.user_id = (user_info.get('userId') or 
                 user_info.get('user_id') or 
                 user_info.get('sub') or 
                 user_info.get('userName'))
    g.token_record = user_info.get('tokenId') or user_info.get('jti') or user_info.get('token_record')


def require_auth(f):
    """
    Decorator to require JWT authentication for API endpoints.
    Skips authentication for OPTIONS requests (CORS preflight).
    
    Usage:
        @api_bp.route('/protected')
        @require_auth
        def protected_endpoint():
            # Access user info via g.user_info
            user_id = g.user_id
            return jsonify({'message': 'Access granted'})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return f(*args, **kwargs)
        
        try:
            # Get token from request
            token = auth_middleware.get_token_from_request()
            if not token:
                return jsonify(AUTHENTICATION_REQUIRED_ERROR), 401
            
            # Validate token
            user_info = auth_middleware.validate_token(token)
            
            # Store user context
            _store_user_context(user_info)
            
            return f(*args, **kwargs)
            
        except Exception as e:
            return _handle_authentication_error(e, "authentication")
    
    return decorated_function


def optional_auth(f):
    """
    Decorator for optional JWT authentication.
    If token is provided, it will be validated and user info stored in g.
    If no token, the endpoint will still work but without user context.
    Skips authentication for OPTIONS requests (CORS preflight).
    
    Usage:
        @api_bp.route('/optional')
        @optional_auth
        def optional_endpoint():
            if hasattr(g, 'user_info'):
                # Token was provided and validated
                user_id = g.user_id
            else:
                # No token provided
                pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == 'OPTIONS':
            return f(*args, **kwargs)
        
        try:
            # Get token from request
            token = auth_middleware.get_token_from_request()
            
            if token:
                # Validate token if provided
                user_info = auth_middleware.validate_token(token)
                _store_user_context(user_info)
            else:
                # No token provided, continue without authentication
                logger.debug("No authentication token provided for optional auth endpoint")
            
            return f(*args, **kwargs)
            
        except (ValidationError, AIServiceError) as e:
            # For optional auth, log but don't fail
            logger.warning(LOG_OPTIONAL_AUTH_FAILED.format(str(e)))
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(LOG_UNEXPECTED_ERROR.format("optional authentication", str(e)))
            return f(*args, **kwargs)
    
    return decorated_function


def get_current_user() -> Optional[Dict[str, Any]]:
    """
    Get current authenticated user information.
    
    Returns:
        User information dictionary or None if not authenticated
    """
    return getattr(g, 'user_info', None)


def get_current_user_id() -> Optional[str]:
    """
    Get current authenticated user ID.
    
    Returns:
        User ID string or None if not authenticated
    """
    return getattr(g, 'user_id', None)


def require_user_access(user_id: str) -> bool:
    """
    Check if current authenticated user has access to the specified user ID.
    This is useful for ensuring users can only access their own data.
    
    Args:
        user_id: User ID to check access for
        
    Returns:
        True if access is allowed
    """
    current_user_id = get_current_user_id()
    if not current_user_id:
        return False
    
    return current_user_id == user_id


def has_role(required_role: str) -> bool:
    """
    Check if current authenticated user has the specified role.
    
    Args:
        required_role: Role to check for (e.g., 'ROLE_PROVIDER')
        
    Returns:
        True if user has the role
    """
    user_info = get_current_user()
    if not user_info:
        return False
    
    # Extract roles from user info (JWT payload)
    roles = []
    
    # Check for roles array
    if 'roles' in user_info and isinstance(user_info['roles'], list):
        roles.extend(user_info['roles'])
    
    # Check for individual role claims (like ROLE_PROVIDER, ROLE_VENDOR)
    for key, value in user_info.items():
        if key.startswith('ROLE_') and value == 'Available':
            roles.append(key)
    
    return required_role in roles


def require_role(required_role: str):
    """
    Decorator to require a specific role for API endpoints.
    
    Usage:
        @api_bp.route('/admin-only')
        @require_auth
        @require_role('ROLE_ADMIN')
        def admin_endpoint():
            return jsonify({'message': 'Admin access granted'})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not has_role(required_role):
                logger.warning(f"Access denied: User does not have required role {required_role}")
                return jsonify({
                    'error': 'Access denied',
                    'message': f'Insufficient permissions. {required_role} required.'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def require_role(required_roles):
    """
    Decorator to require specific roles for API access.
    
    Args:
        required_roles: List of roles that can access the endpoint
        
    Usage:
        @api_bp.route('/admin-only')
        @require_role(['ROLE_ADMIN'])
        def admin_only_endpoint():
            pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Skip role check for OPTIONS requests (CORS preflight)
            if request.method == "OPTIONS":
                return f(*args, **kwargs)
            
            try:
                # Get token from request
                token = auth_middleware.get_token_from_request()
                if not token:
                    return jsonify(AUTHENTICATION_REQUIRED_ERROR), 401
                
                # Validate token
                user_info = auth_middleware.validate_token(token)
                
                # Check if user has required role
                user_roles = []
                for key, value in user_info.items():
                    if key.startswith('ROLE_') and value == 'Available':
                        user_roles.append(key)
                
                logger.info(f"User roles: {user_roles}")
                logger.info(f"Required roles: {required_roles}")
                
                # Check if user has any of the required roles
                has_required_role = any(role in user_roles for role in required_roles)
                
                if not has_required_role:
                    logger.warning(f"Access denied: User roles {user_roles} do not include required roles {required_roles}")
                    return jsonify({
                        'error': 'Access denied',
                        'message': f'This endpoint requires one of the following roles: {", ".join(required_roles)}',
                        'user_roles': user_roles,
                        'required_roles': required_roles
                    }), 403
                
                # Store user context
                _store_user_context(user_info)
                
                return f(*args, **kwargs)
                
            except ValidationError as e:
                return _handle_authentication_error(e, "role_validation")
            except AIServiceError as e:
                return _handle_authentication_error(e, "role_validation")
            except Exception as e:
                logger.error(f"Unexpected error in role validation: {str(e)}")
                return _handle_authentication_error(e, "role_validation")
        
        return decorated_function
    return decorator


def require_session_auth(f):
    """
    Decorator to require session-based authentication.
    Creates or retrieves session for the authenticated user.
    
    Usage:
        @api_bp.route('/endpoint')
        @require_session_auth
        def endpoint():
            # Access session data via g.session_id and g.session_data
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == "OPTIONS":
            return f(*args, **kwargs)
        
        try:
            # Get token from request
            token = auth_middleware.get_token_from_request()
            if not token:
                return jsonify(AUTHENTICATION_REQUIRED_ERROR), 401
            
            # Validate token
            user_info = auth_middleware.validate_token(token)
            
            # Store user context
            _store_user_context(user_info)
            
            # Get or create session for this user
            user_id = (user_info.get('userId') or 
                      user_info.get('user_id') or 
                      user_info.get('sub') or 
                      user_info.get('userName'))
            user_email = user_info.get('user_email')
            
            # Debug logging for user ID extraction
            logger.debug(f"JWT payload fields: {list(user_info.keys())}")
            logger.debug(f"Extracted user_id: {user_id}")
            logger.debug(f"Extracted user_email: {user_email}")
            
            # Check if user has existing session
            existing_sessions = session_manager.get_user_sessions(user_id)
            session_id = None
            
            if existing_sessions:
                # Use the most recent session
                session_id = existing_sessions[0]  # For now, use first session
                session = session_manager.get_session(session_id)
                if not session:  # Session expired
                    session_id = None
            
            if not session_id:
                # Create new session
                session_id = session_manager.create_session(user_id, user_email)
            
            # Store session info in Flask context
            g.session_id = session_id
            try:
                g.session_data = session_manager.get_session_data(session_id)
                logger.debug(f"Session data retrieved successfully for session {session_id}")
            except Exception as e:
                logger.error(f"Error getting session data for {session_id}: {str(e)}")
                g.session_data = None
            
            return f(*args, **kwargs)
            
        except ValidationError as e:
            return _handle_authentication_error(e, "authentication")
        except AIServiceError as e:
            return _handle_authentication_error(e, "authentication")
        except Exception as e:
            logger.error(f"Unexpected error in session authentication: {str(e)}")
            logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return _handle_authentication_error(e, "authentication")
    
    return decorated_function
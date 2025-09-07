"""
Constants and configuration values for the analytics API.
"""

# JWT Error Responses
INVALID_TOKEN_ERROR = {
    "error_type": "invalid_token",
    "status_code": 401,
    "message": "Invalid token"
}

AUTHENTICATION_REQUIRED_ERROR = {
    'error': 'Authentication required',
    'message': 'JWT token not provided'
}

INVALID_TOKEN_RESPONSE = {
    'error': 'Invalid token',
    'message': 'Invalid token'
}

# JWT Configuration
JWT_ALGORITHMS = ["HS256", "HS512", "RS256", "RS512", "ES256", "ES512"]
DEFAULT_JWT_ALGORITHMS = ["HS256"]

# JWT Options
DEFAULT_JWT_OPTIONS = {"verify_exp": True}

# HTTP Status Codes
HTTP_UNAUTHORIZED = 401
HTTP_INTERNAL_SERVER_ERROR = 500

# Token Headers
X_AUTH_TOKEN_HEADER = 'X-Auth-Token'
AUTHORIZATION_HEADER = 'Authorization'
BEARER_PREFIX = 'Bearer '

# Query Parameters
TOKEN_QUERY_PARAM = 'token'

# Mock Data
MOCK_USER_ID = '12345'
MOCK_USERNAME = 'testuser'
MOCK_USER_EMAIL = 'test@example.com'

# Test Token
TEST_TOKEN = 'test-token'

# Role-Based Access Control
REQUIRED_ROLE = "ROLE_VENDOR"
ROLE_ACCESS_DENIED_ERROR = {
    'error': 'Access denied',
    'message': 'Insufficient permissions. ROLE_VENDOR required.'
}

# Logging Messages
LOG_TOKEN_FOUND = "Found {} header: {}..."
LOG_NO_TOKEN_FOUND = "No JWT token found in request"
LOG_AUTHENTICATION_FAILED = "Authentication failed: {}"
LOG_OPTIONAL_AUTH_FAILED = "Optional authentication failed: {}"
LOG_UNEXPECTED_ERROR = "Unexpected error in {}: {}"
LOG_ROLE_ACCESS_DENIED = "Access denied for user {}: Required role {} not found"

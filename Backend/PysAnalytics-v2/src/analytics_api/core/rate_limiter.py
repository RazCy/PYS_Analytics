"""
Rate limiting implementation for API endpoints.
"""

import time
from typing import Dict, Optional, Tuple
from collections import defaultdict, deque
from threading import Lock
from datetime import datetime, timedelta
from functools import wraps

from .logging import logger
from .exceptions import ValidationError


class RateLimiter:
    """Token bucket rate limiter implementation."""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
        self.lock = Lock()
    
    def is_allowed(self, identifier: str) -> Tuple[bool, Dict[str, int]]:
        """
        Check if request is allowed for given identifier.
        
        Args:
            identifier: Unique identifier (IP, user_id, etc.)
            
        Returns:
            Tuple of (is_allowed, rate_limit_info)
        """
        current_time = time.time()
        
        with self.lock:
            # Clean old requests
            cutoff_time = current_time - self.window_seconds
            while self.requests[identifier] and self.requests[identifier][0] < cutoff_time:
                self.requests[identifier].popleft()
            
            # Check if under limit
            request_count = len(self.requests[identifier])
            
            if request_count < self.max_requests:
                # Add current request
                self.requests[identifier].append(current_time)
                
                return True, {
                    'remaining': self.max_requests - request_count - 1,
                    'reset_time': int(current_time + self.window_seconds),
                    'limit': self.max_requests
                }
            else:
                # Rate limit exceeded
                oldest_request = self.requests[identifier][0]
                reset_time = int(oldest_request + self.window_seconds)
                
                return False, {
                    'remaining': 0,
                    'reset_time': reset_time,
                    'limit': self.max_requests
                }


class RateLimitManager:
    """Manages multiple rate limiters for different endpoints and user types."""
    
    def __init__(self):
        """Initialize rate limit manager."""
        self.limiters: Dict[str, RateLimiter] = {}
        self.default_limiter = RateLimiter(max_requests=100, window_seconds=60)
        
        # Define rate limits for different endpoint types
        self.endpoint_limits = {
            'upload': RateLimiter(max_requests=10, window_seconds=300),  # 10 uploads per 5 minutes
            'database': RateLimiter(max_requests=30, window_seconds=60),  # 30 database operations per minute
            'analysis': RateLimiter(max_requests=50, window_seconds=60),  # 50 analyses per minute
            'prediction': RateLimiter(max_requests=100, window_seconds=60),  # 100 predictions per minute
            'recommendation': RateLimiter(max_requests=30, window_seconds=60),  # 30 recommendations per minute
            'ai_analysis': RateLimiter(max_requests=20, window_seconds=60),  # 20 AI analyses per minute
            'default': RateLimiter(max_requests=100, window_seconds=60)  # Default limit
        }
    
    def get_limiter(self, endpoint_type: str) -> RateLimiter:
        """Get rate limiter for endpoint type."""
        return self.endpoint_limits.get(endpoint_type, self.endpoint_limits['default'])
    
    def check_rate_limit(self, identifier: str, endpoint_type: str = 'default') -> Tuple[bool, Dict[str, int]]:
        """
        Check rate limit for identifier and endpoint type.
        
        Args:
            identifier: Unique identifier
            endpoint_type: Type of endpoint
            
        Returns:
            Tuple of (is_allowed, rate_limit_info)
        """
        limiter = self.get_limiter(endpoint_type)
        return limiter.is_allowed(identifier)
    
    def get_rate_limit_headers(self, identifier: str, endpoint_type: str = 'default') -> Dict[str, str]:
        """
        Get rate limit headers for response.
        
        Args:
            identifier: Unique identifier
            endpoint_type: Type of endpoint
            
        Returns:
            Dictionary of rate limit headers
        """
        is_allowed, info = self.check_rate_limit(identifier, endpoint_type)
        
        return {
            'X-RateLimit-Limit': str(info['limit']),
            'X-RateLimit-Remaining': str(info['remaining']),
            'X-RateLimit-Reset': str(info['reset_time']),
            'X-RateLimit-Window': '60'  # seconds
        }


class RateLimitDecorator:
    """Decorator for applying rate limiting to endpoints."""
    
    def __init__(self, endpoint_type: str = 'default', identifier_func=None):
        """
        Initialize rate limit decorator.
        
        Args:
            endpoint_type: Type of endpoint for rate limiting
            identifier_func: Function to extract identifier from request
        """
        self.endpoint_type = endpoint_type
        self.identifier_func = identifier_func or self._default_identifier
        self.rate_limit_manager = RateLimitManager()
    
    def _default_identifier(self, request) -> str:
        """Default identifier function using IP address."""
        return request.remote_addr or 'unknown'
    
    def __call__(self, func):
        """Apply rate limiting to function."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            from flask import request, jsonify, g
            
            # Get identifier
            identifier = self.identifier_func(request)
            
            # Check rate limit
            is_allowed, rate_info = self.rate_limit_manager.check_rate_limit(
                identifier, self.endpoint_type
            )
            
            if not is_allowed:
                logger.warning(f"Rate limit exceeded for {identifier} on {self.endpoint_type}")
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': f'Too many requests. Try again in {rate_info["reset_time"] - int(time.time())} seconds',
                    'retry_after': rate_info['reset_time'] - int(time.time())
                }), 429
            
            # Add rate limit headers to response
            response = func(*args, **kwargs)
            if isinstance(response, tuple) and len(response) == 2:
                # Response is (data, status_code)
                data, status_code = response
                if isinstance(data, dict):
                    data.update(rate_info)
                    return data, status_code
                else:
                    # For JSON responses, we need to modify the response
                    from flask import make_response
                    resp = make_response(data)
                    resp.headers.update(self.rate_limit_manager.get_rate_limit_headers(
                        identifier, self.endpoint_type
                    ))
                    return resp, status_code
            else:
                # Single response object
                return response
        
        return wrapper


# Global rate limit manager
rate_limit_manager = RateLimitManager()

# Convenience decorators
def rate_limit(endpoint_type: str = 'default', identifier_func=None):
    """Rate limiting decorator."""
    return RateLimitDecorator(endpoint_type, identifier_func)


def get_user_identifier(request) -> str:
    """Get user identifier from request (user_id if available, otherwise IP)."""
    from flask import g
    
    # Try to get user_id from session
    if hasattr(g, 'user_id') and g.user_id:
        return f"user_{g.user_id}"
    
    # Fallback to IP address
    return request.remote_addr or 'unknown'

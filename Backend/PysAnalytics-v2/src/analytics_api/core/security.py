"""
Security utilities for production deployment.
"""

import hashlib
import hmac
import secrets
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

from .logging import logger


class SecurityUtils:
    """Security utilities for production."""
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """Generate cryptographically secure random token."""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def hash_password(password: str, salt: str = None) -> tuple:
        """Hash password with salt using PBKDF2."""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Use PBKDF2 with SHA-256
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # iterations
        )
        
        return password_hash.hex(), salt
    
    @staticmethod
    def verify_password(password: str, password_hash: str, salt: str) -> bool:
        """Verify password against hash."""
        computed_hash, _ = SecurityUtils.hash_password(password, salt)
        return hmac.compare_digest(computed_hash, password_hash)
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate API key for service authentication."""
        return f"ak_{secrets.token_urlsafe(32)}"
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename to prevent path traversal attacks."""
        import os
        import re
        
        # Remove path components
        filename = os.path.basename(filename)
        
        # Remove dangerous characters
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        
        # Limit length
        filename = filename[:255]
        
        # Ensure it's not empty
        if not filename:
            filename = "file"
        
        return filename
    
    @staticmethod
    def validate_file_path(file_path: str, allowed_directories: list = None) -> bool:
        """Validate file path to prevent directory traversal."""
        import os
        
        if allowed_directories is None:
            allowed_directories = ['/tmp', '/var/tmp']
        
        # Resolve path
        resolved_path = os.path.realpath(file_path)
        
        # Check if path is within allowed directories
        for allowed_dir in allowed_directories:
            if resolved_path.startswith(os.path.realpath(allowed_dir)):
                return True
        
        return False


class SecurityHeaders:
    """Security headers for HTTP responses."""
    
    @staticmethod
    def get_security_headers() -> Dict[str, str]:
        """Get comprehensive security headers."""
        return {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
            'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'",
            'X-Permitted-Cross-Domain-Policies': 'none'
        }
    
    @staticmethod
    def add_security_headers(response):
        """Add security headers to Flask response."""
        for header, value in SecurityHeaders.get_security_headers().items():
            response.headers[header] = value
        return response


class InputSanitizer:
    """Input sanitization for security."""
    
    @staticmethod
    def sanitize_sql_input(value: str) -> str:
        """Sanitize input to prevent SQL injection."""
        if not isinstance(value, str):
            return str(value)
        
        # Remove SQL injection patterns
        import re
        dangerous_patterns = [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
            r'(\b(OR|AND)\s+\d+\s*=\s*\d+)',
            r'(\'|\"|;|--|\/\*|\*\/)',
            r'(\bUNION\b.*\bSELECT\b)',
            r'(\bDROP\b.*\bTABLE\b)'
        ]
        
        sanitized = value
        for pattern in dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
        
        return sanitized.strip()
    
    @staticmethod
    def sanitize_html_input(value: str) -> str:
        """Sanitize input to prevent XSS."""
        if not isinstance(value, str):
            return str(value)
        
        # HTML encode special characters
        html_entities = {
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#x27;',
            '&': '&amp;',
            '/': '&#x2F;'
        }
        
        sanitized = value
        for char, entity in html_entities.items():
            sanitized = sanitized.replace(char, entity)
        
        return sanitized
    
    @staticmethod
    def sanitize_file_content(content: bytes) -> bytes:
        """Sanitize file content to prevent malicious uploads."""
        # Check for common malicious patterns
        malicious_patterns = [
            b'<script',
            b'javascript:',
            b'vbscript:',
            b'data:text/html',
            b'<?php',
            b'<%',
            b'<%='
        ]
        
        content_lower = content.lower()
        for pattern in malicious_patterns:
            if pattern in content_lower:
                logger.warning(f"Potentially malicious content detected: {pattern}")
                # In production, you might want to reject the file
                # For now, we'll just log it
        
        return content


# Global security utilities
security_utils = SecurityUtils()
security_headers = SecurityHeaders()
input_sanitizer = InputSanitizer()

#!/usr/bin/env python3
"""
Test live authentication with actual JWT token
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from analytics_api.core.auth import AuthMiddleware
from analytics_api.core.constants import REQUIRED_ROLE

def test_live_authentication():
    """Test authentication with a mock JWT token"""
    print("🔐 Testing Live Authentication")
    print("=" * 50)
    
    auth_middleware = AuthMiddleware()
    
    # Test with your actual JWT payload
    mock_payload = {
        'jti': '6a9caaca-05c6-44f2-945a-4fef42d86c81',
        'iat': 1757011898,
        'sub': '6382517181',
        'iss': 'anandplays',
        'ROLE_PROVIDER': 'Available',
        'ROLE_VENDOR': 'Available',
        'exp': 1758483127
    }
    
    print(f"Required Role: {REQUIRED_ROLE}")
    print(f"Testing with payload: {mock_payload}")
    print()
    
    try:
        # Test the validate_token method directly
        print("Testing validate_token method...")
        result = auth_middleware.validate_token("test-token")  # This will use mock data
        print(f"✅ Authentication successful: {result}")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        print(f"Error type: {type(e)}")
        if hasattr(e, 'details'):
            print(f"Error details: {e.details}")
    
    print()
    print("Checking if the issue is with the JWT service...")
    
    # Test role extraction directly
    roles = auth_middleware._extract_roles_from_payload(mock_payload)
    print(f"Extracted roles: {roles}")
    
    has_permission = auth_middleware._check_role_permission(mock_payload)
    print(f"Has permission: {has_permission}")
    
    if has_permission:
        print("✅ Role check passes - the issue might be elsewhere")
    else:
        print("❌ Role check fails - there's an issue with role extraction")

if __name__ == "__main__":
    test_live_authentication()

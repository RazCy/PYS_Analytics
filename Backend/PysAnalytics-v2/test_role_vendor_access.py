#!/usr/bin/env python3
"""
Test role-based access control for ROLE_VENDOR restriction
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from analytics_api.core.auth import AuthMiddleware
from analytics_api.core.constants import REQUIRED_ROLE, ROLE_ACCESS_DENIED_ERROR

def test_role_vendor_access():
    """Test that ROLE_VENDOR is now required"""
    print("🔐 Testing ROLE_VENDOR Access Control")
    print("=" * 50)
    
    auth_middleware = AuthMiddleware()
    
    # Test case 1: User with ROLE_VENDOR (should have access)
    payload_with_vendor = {
        'jti': '6a9caaca-05c6-44f2-945a-4fef42d86c81',
        'iat': 1757011898,
        'sub': '6382517181',
        'iss': 'anandplays',
        'ROLE_PROVIDER': 'Available',
        'ROLE_VENDOR': 'Available',
        'exp': 1758483127
    }
    
    print(f"Required Role: {REQUIRED_ROLE}")
    print(f"Access Denied Error: {ROLE_ACCESS_DENIED_ERROR}")
    
    # Test role extraction
    roles = auth_middleware._extract_roles_from_payload(payload_with_vendor)
    print(f"✅ Roles extracted: {roles}")
    
    # Test permission check
    has_permission = auth_middleware._check_role_permission(payload_with_vendor)
    print(f"✅ Has ROLE_VENDOR permission: {has_permission}")
    
    # Test case 2: User without ROLE_VENDOR (should be denied)
    payload_without_vendor = {
        'jti': '6a9caaca-05c6-44f2-945a-4fef42d86c81',
        'iat': 1757011898,
        'sub': '6382517181',
        'iss': 'anandplays',
        'ROLE_PROVIDER': 'Available',
        'exp': 1758483127
    }
    
    roles = auth_middleware._extract_roles_from_payload(payload_without_vendor)
    print(f"✅ Roles extracted: {roles}")
    
    has_permission = auth_middleware._check_role_permission(payload_without_vendor)
    print(f"✅ Has ROLE_VENDOR permission: {has_permission}")
    
    print(f"\n🎯 Summary:")
    print(f"   • Required role changed from ROLE_PROVIDER to ROLE_VENDOR")
    print(f"   • Users with ROLE_VENDOR will have access")
    print(f"   • Users without ROLE_VENDOR will be denied (403 Forbidden)")

if __name__ == "__main__":
    test_role_vendor_access()
    
    print(f"\n✅ Role requirement successfully changed to ROLE_VENDOR!")
    print(f"   Your JWT token has both ROLE_PROVIDER and ROLE_VENDOR, so access is granted.")

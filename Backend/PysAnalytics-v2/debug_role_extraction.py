#!/usr/bin/env python3
"""
Debug role extraction from JWT payload
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from analytics_api.core.auth import AuthMiddleware
from analytics_api.core.constants import REQUIRED_ROLE

def debug_role_extraction():
    """Debug role extraction from your JWT payload"""
    print("🔍 Debugging Role Extraction")
    print("=" * 50)
    
    auth_middleware = AuthMiddleware()
    
    # Your actual JWT payload from the logs
    your_jwt_payload = {
        'jti': '6a9caaca-05c6-44f2-945a-4fef42d86c81',
        'iat': 1757011898,
        'sub': '6382517181',
        'iss': 'anandplays',
        'ROLE_PROVIDER': 'Available',
        'ROLE_VENDOR': 'Available',
        'exp': 1758483127
    }
    
    print(f"Required Role: {REQUIRED_ROLE}")
    print(f"Your JWT Payload: {your_jwt_payload}")
    print()
    
    # Step 1: Extract roles
    print("Step 1: Extracting roles from payload...")
    roles = auth_middleware._extract_roles_from_payload(your_jwt_payload)
    print(f"Extracted roles: {roles}")
    print(f"Roles type: {type(roles)}")
    print()
    
    # Step 2: Check if ROLE_VENDOR is in roles
    print("Step 2: Checking for ROLE_VENDOR...")
    has_vendor_role = REQUIRED_ROLE in roles
    print(f"REQUIRED_ROLE in roles: {has_vendor_role}")
    print(f"REQUIRED_ROLE: '{REQUIRED_ROLE}'")
    print(f"Roles list: {roles}")
    print()
    
    # Step 3: Check each role individually
    print("Step 3: Checking each role individually...")
    for i, role in enumerate(roles):
        print(f"  Role {i}: '{role}' (type: {type(role)})")
        print(f"  Role == REQUIRED_ROLE: {role == REQUIRED_ROLE}")
        print(f"  Role in REQUIRED_ROLE: {role in REQUIRED_ROLE}")
        print(f"  REQUIRED_ROLE in role: {REQUIRED_ROLE in role}")
        print()
    
    # Step 4: Test permission check
    print("Step 4: Testing permission check...")
    has_permission = auth_middleware._check_role_permission(your_jwt_payload)
    print(f"Has permission: {has_permission}")
    print()
    
    # Step 5: Debug the role extraction logic
    print("Step 5: Debugging role extraction logic...")
    roles_debug = []
    
    # Check for roles array
    if 'roles' in your_jwt_payload and isinstance(your_jwt_payload['roles'], list):
        roles_debug.extend(your_jwt_payload['roles'])
        print(f"Found roles array: {your_jwt_payload['roles']}")
    else:
        print("No roles array found")
    
    # Check for individual role claims
    print("Checking individual role claims:")
    for key, value in your_jwt_payload.items():
        if key.startswith('ROLE_'):
            print(f"  Found role claim: {key} = {value}")
            if value == 'Available':
                roles_debug.append(key)
                print(f"    Added to roles: {key}")
            else:
                print(f"    Not added (value != 'Available'): {value}")
    
    print(f"Final roles list: {roles_debug}")
    print(f"ROLE_VENDOR in final list: {'ROLE_VENDOR' in roles_debug}")

if __name__ == "__main__":
    debug_role_extraction()

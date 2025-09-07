#!/usr/bin/env python3
"""
Generate a test JWT token with the correct secret key for testing
"""

import jwt
from datetime import datetime, timedelta

# Use the same secret key as in the application
SECRET_KEY = "COEUZ#username#ARSMVS_CRICKET"
ALGORITHM = "HS256"
EXPIRATION_MS = 30000  # 30 seconds to match parent app

def generate_test_token():
    """Generate a test JWT token with 30-second expiration"""
    payload = {
        'user_id': '12345',
        'username': 'testuser',
        'user_email': 'test@example.com',
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(milliseconds=EXPIRATION_MS)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    print(f"Generated JWT token: {token}")
    print(f"\nUse this token in your API calls:")
    print(f"X-Auth-Token: {token}")
    return token

if __name__ == "__main__":
    generate_test_token()

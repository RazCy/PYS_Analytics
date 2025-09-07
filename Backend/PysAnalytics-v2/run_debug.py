#!/usr/bin/env python3
"""
Run the analytics API server in debug mode
"""

import os
import sys

# Set debug environment variables
os.environ['DEBUG'] = 'true'
os.environ['LOG_LEVEL'] = 'DEBUG'

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the application
try:
    from src.analytics_api.main import app
    
    print("🚀 Starting Analytics API in DEBUG mode...")
    print("=" * 50)
    print(f"Debug mode: {os.environ.get('DEBUG', 'false')}")
    print(f"Log level: {os.environ.get('LOG_LEVEL', 'INFO')}")
    print(f"JWT Secret: {os.environ.get('JWT_SECRET_KEY', 'COEUZ#username#ARSMVS_CRICKET')[:10]}...")
    print("=" * 50)
    
    # Run the Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )
    
except Exception as e:
    print(f"❌ Failed to start server: {e}")
    import traceback
    traceback.print_exc()

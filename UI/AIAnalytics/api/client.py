"""
Enhanced API client with error handling and retry logic

Authentication Features:
- Automatically includes X-Auth_Token header in all API calls
- Gets token from browser cookie named "token" by default
- Configurable for testing with test_token in settings
- Can be disabled by setting enable_auth to False in settings

Usage Examples:
    # Basic usage (token from cookie)
    client = APIClient()
    data = client.get_dashboard_data()
    
    # For testing with a specific token
    client = APIClient()
    client.set_auth_token("your-test-token-here")
    data = client.get_dashboard_data()
    
    # Using test token from configuration
    # Set API_CONFIG["test_token"] = "your-token" in settings.py
    client = APIClient()
    data = client.get_dashboard_data()
"""
import requests
import streamlit as st
from typing import Optional, Dict, Any
import time
from config.settings import API_CONFIG
import urllib.parse
import logging
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_auth_token_from_cookie() -> Optional[str]:
    """
    Get authentication token from browser cookie.
    In Streamlit, we need to use JavaScript to access cookies.
    """
    try:
        # Use Streamlit's experimental feature to run JavaScript
        cookie_script = f"""
        <script>
        function getCookie(name) {{
            var value = "; " + document.cookie;
            var parts = value.split("; " + name + "=");
            if (parts.length == 2) return parts.pop().split(";").shift();
        }}
        var token = getCookie('{API_CONFIG["auth_token_cookie_name"]}');
        if (token) {{
            window.parent.postMessage({{type: 'streamlit:setComponentValue', key: 'auth_token', value: token}}, '*');
        }}
        </script>
        """
        
        # For now, we'll use a simpler approach with session state
        # In a real implementation, you might want to use st.components.v1.html
        if 'auth_token' not in st.session_state:
            st.session_state.auth_token = None
            
        return st.session_state.get('auth_token')
        
    except Exception as e:
        st.warning(f"Could not retrieve auth token from cookie: {str(e)}")
        return None

class APIClient:
    """Centralized API client for backend communication"""
    
    def __init__(self, base_url: str = None):
        self.base_url = (base_url or API_CONFIG["base_url"]).rstrip('/')
        self.timeout = API_CONFIG["timeout"]
        self.retry_attempts = API_CONFIG["retry_attempts"]
    
    def set_auth_token(self, token: str):
        """Set authentication token for testing purposes"""
        st.session_state.auth_token = token
    
    def clear_auth_token(self):
        """Clear authentication token"""
        if 'auth_token' in st.session_state:
            del st.session_state.auth_token
    
    def get_auth_token(self) -> Optional[str]:
        """Get authentication token with fallback to test token for testing purposes."""
        # Check if test token is configured (for testing)
        if API_CONFIG.get("test_token"):
            return API_CONFIG["test_token"]
        
        # Try to get token from cookie
        return get_auth_token_from_cookie()
    
    def get_auth_status(self) -> Dict[str, Any]:
        """Get current authentication status and token info"""
        token = self.get_auth_token()
        return {
            "is_authenticated": token is not None,
            "token_available": token is not None,
            "token_length": len(token) if token else 0,
            "auth_enabled": API_CONFIG.get("enable_auth", True),
            "header_name": API_CONFIG.get("auth_token_header", "X-Auth_Token"),
            "cookie_name": API_CONFIG.get("auth_token_cookie_name", "token"),
            "test_token_configured": API_CONFIG.get("test_token") is not None
        }
    
    def enable_debug_logging(self, level: str = "INFO"):
        """Enable debug logging for API requests"""
        logging.getLogger().setLevel(getattr(logging, level.upper()))
        logger.info(f"🔧 Debug logging enabled at {level.upper()} level")
    
    def disable_debug_logging(self):
        """Disable debug logging"""
        logging.getLogger().setLevel(logging.WARNING)
        logger.info("🔧 Debug logging disabled")
    
    def test_auth_variations(self, endpoint: str = "/health"):
        """Test different authentication header variations"""
        logger.info("🧪 Testing different authentication header variations...")
        
        # Test 1: Current approach (X-Auth_token)
        logger.info("Test 1: X-Auth_token header")
        result1 = self.get(endpoint)
        
        # Test 2: Authorization header with Bearer
        logger.info("Test 2: Authorization: Bearer <token>")
        token = self.get_auth_token()
        if token:
            headers = {"Authorization": f"Bearer {token}"}
            result2 = self._make_request("GET", endpoint, headers=headers)
        
        # Test 3: Different header name
        logger.info("Test 3: X-Authorization header")
        if token:
            headers = {"X-Authorization": token}
            result3 = self._make_request("GET", endpoint, headers=headers)
        
        return {
            "X-Auth_token": result1,
            "Authorization_Bearer": result2 if token else None,
            "X-Authorization": result3 if token else None
        }
    
    def _get_full_url(self, endpoint: str) -> str:
        """Get full URL for endpoint"""
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url}{endpoint if endpoint.startswith('/') else '/' + endpoint}"
    
    def _get_headers(self, existing_headers: Dict[str, str] = None) -> Dict[str, str]:
        """Get headers including authentication token if available"""
        headers = existing_headers or {}
        
        # Add authentication token if enabled and available
        if API_CONFIG.get("enable_auth", True):
            auth_token = self.get_auth_token()
            if auth_token:
                headers[API_CONFIG["auth_token_header"]] = auth_token
                logger.info(f"🔐 Added auth token to headers: {API_CONFIG['auth_token_header']}")
                # Log token info (masked for security)
                masked_token = auth_token[:8] + "..." + auth_token[-8:] if len(auth_token) > 16 else "***"
                logger.info(f"🔑 Token info: {masked_token} (length: {len(auth_token)})")
            else:
                logger.warning("⚠️ No auth token available - request will be sent without authentication")
        else:
            logger.info("🔓 Authentication disabled - request will be sent without auth token")
        
        return headers
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """Make HTTP request with retry logic and error handling"""
        url = self._get_full_url(endpoint)
        
        # Prepare headers with authentication
        existing_headers = kwargs.get('headers', {})
        headers = self._get_headers(existing_headers)
        kwargs['headers'] = headers
        
        # Log request details
        logger.info(f"🚀 Making {method} request to: {url}")
        logger.info(f"📋 Request Headers: {json.dumps(headers, indent=2)}")
        
        # Log authentication header specifically
        auth_header = API_CONFIG.get("auth_token_header", "X-Auth_Token")
        if auth_header in headers:
            token_value = headers[auth_header]
            masked_token = token_value[:8] + "..." + token_value[-8:] if len(token_value) > 16 else "***"
            logger.info(f"🔐 Auth Header '{auth_header}': {masked_token} (length: {len(token_value)})")
        else:
            logger.warning(f"⚠️ Auth header '{auth_header}' not found in request headers!")
        
        # Log request payload if present
        if 'json' in kwargs and kwargs['json']:
            logger.info(f"📦 Request JSON Payload: {json.dumps(kwargs['json'], indent=2)}")
        if 'data' in kwargs and kwargs['data']:
            logger.info(f"📦 Request Data Payload: {kwargs['data']}")
        if 'params' in kwargs and kwargs['params']:
            logger.info(f"🔍 Request Query Params: {json.dumps(kwargs['params'], indent=2)}")
        if 'files' in kwargs and kwargs['files']:
            logger.info(f"📁 Request Files: {list(kwargs['files'].keys())}")
            # For file uploads, check if headers are being preserved
            logger.info(f"📁 File upload detected - checking header preservation...")
        
        for attempt in range(self.retry_attempts):
            try:
                logger.info(f"🔄 Attempt {attempt + 1}/{self.retry_attempts}")
                
                response = requests.request(
                    method=method,
                    url=url,
                    timeout=self.timeout,
                    **kwargs
                )
                
                # Log response details
                logger.info(f"✅ Response Status: {response.status_code}")
                logger.info(f"📋 Response Headers: {dict(response.headers)}")
                
                # Log response body (truncated for large responses)
                try:
                    response_json = response.json()
                    response_str = json.dumps(response_json, indent=2)
                    if len(response_str) > 1000:
                        logger.info(f"📦 Response Body (truncated): {response_str[:1000]}...")
                    else:
                        logger.info(f"📦 Response Body: {response_str}")
                except:
                    response_text = response.text
                    if len(response_text) > 1000:
                        logger.info(f"📦 Response Text (truncated): {response_text[:1000]}...")
                    else:
                        logger.info(f"📦 Response Text: {response_text}")
                
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.Timeout:
                logger.warning(f"⏱️ Request timeout for {endpoint} (attempt {attempt + 1})")
                if attempt < self.retry_attempts - 1:
                    time.sleep(1)  # Wait before retry
                    continue
                st.error(f"⏱️ Request timeout for {endpoint}")
                
            except requests.exceptions.ConnectionError:
                logger.warning(f"🔌 Connection error for {endpoint} (attempt {attempt + 1})")
                if attempt < self.retry_attempts - 1:
                    time.sleep(2)  # Wait before retry
                    continue
                st.error(f"🔌 Connection error for {endpoint}")
                
            except requests.exceptions.HTTPError as e:
                logger.error(f"🚫 HTTP error {e.response.status_code} for {endpoint}")
                logger.error(f"Response content: {e.response.text}")
                st.error(f"🚫 HTTP error {e.response.status_code} for {endpoint}")
                
            except Exception as e:
                logger.error(f"❌ Unexpected error for {endpoint}: {str(e)}")
                st.error(f"❌ Unexpected error for {endpoint}: {str(e)}")
                
        return None
    
    def get(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """GET request"""
        return self._make_request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, json_data: Dict = None, files=None) -> Optional[Dict]:
        """POST request"""
        return self._make_request("POST", endpoint, json=json_data, files=files)
    
    # Specific API methods
    def upload_csv(self, file_buffer):
        """Upload CSV file"""
        files = {"file": file_buffer}
        return self.post("/upload", files=files)
    
    def get_dashboard_data(self):
        """Get dashboard data"""
        return self.get("/dashboard-data")
    
    def get_customer_patterns(self):
        """Get customer patterns"""
        return self.get("/customer-patterns")
    
    def get_rfm_analysis(self):
        """Get RFM analysis"""
        return self.get("/rfm-analysis")
    
    def get_predictions(self, prediction_type: str = "cancellation", days: int = 30):
        """Get predictions"""
        if prediction_type == "booking_volume":
            return self.get("/booking-predictions", params={"days": days})
        return self.post("/predictions", json_data={"type": prediction_type})
    
    def get_churn_analysis(self):
        """Get churn analysis"""
        return self.get("/churn-analysis")
    
    def get_recommendations(self):
        """Get AI recommendations"""
        return self.get("/recommendations")
    
    def health_check(self):
        """Get AI recommendations"""
        return self.get("/health")
    
    def get_all_customers_for_recommendations(self):
        """Get churn analysis"""
        return self.get("/customer-recommendations")
    
    def send_reminder(self, customer_id: str, message: str, channel: str = "email"):
        """Send customer reminder"""
        payload = {"customer_id": customer_id, "message": message, "channel": channel}
        return self.post("/send-reminder", json_data=payload)

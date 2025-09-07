"""
API Client Module
================

Centralized API client for all backend communications.
Handles all HTTP requests, error handling, and response processing.
"""

import requests
import streamlit as st
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
import time

from config.settings import get_api_config, get_debug_mode

class APIClient:
    """Enhanced API client for backend communication with error handling and retry logic"""
    
    def __init__(self, custom_config: Dict = None):
        """
        Initialize API client with configuration
        
        Args:
            custom_config: Optional custom configuration overrides
        """
        self.config = custom_config or get_api_config()
        self.base_url = self.config["base_url"].rstrip('/')
        self.timeout = self.config["timeout"]
        self.retry_attempts = self.config["retry_attempts"]
        self.debug_mode = get_debug_mode()
        
        # Request session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'AI-Analytics-Dashboard/1.0'
        })
    
    def _get_full_url(self, endpoint: str) -> str:
        """
        Get full URL for endpoint
        
        Args:
            endpoint: API endpoint path
            
        Returns:
            Complete URL for the endpoint
        """
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url}{endpoint if endpoint.startswith('/') else '/' + endpoint}"
    
    def _log_request(self, method: str, url: str, payload: Any = None):
        """Log request details in debug mode"""
        if self.debug_mode:
            st.write(f"🔍 DEBUG: {method} {url}")
            if payload:
                st.write(f"📤 Payload: {payload}")
    
    def _handle_response(self, response: requests.Response, endpoint: str) -> Optional[Dict]:
        """
        Handle API response with proper error handling
        
        Args:
            response: HTTP response object
            endpoint: API endpoint for error context
            
        Returns:
            Parsed JSON response or None on error
        """
        try:
            response.raise_for_status()
            
            if response.status_code == 204:  # No content
                return {"success": True}
            
            json_response = response.json()
            
            if self.debug_mode:
                st.write(f"📥 Response: {json_response}")
            
            return json_response
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP {response.status_code} error for {endpoint}"
            if response.status_code == 404:
                error_msg = f"Endpoint not found: {endpoint}"
            elif response.status_code == 500:
                error_msg = f"Server error for {endpoint}. Please try again later."
            elif response.status_code == 403:
                error_msg = f"Access denied for {endpoint}. Check permissions."
            
            st.error(f"❌ {error_msg}")
            return None
            
        except requests.exceptions.Timeout:
            st.error(f"⏱️ Request timeout for {endpoint}. Please try again.")
            return None
            
        except requests.exceptions.ConnectionError:
            st.error(f"🔌 Connection error. Please check if the API server is running.")
            return None
            
        except json.JSONDecodeError:
            st.error(f"📄 Invalid JSON response from {endpoint}")
            return None
            
        except Exception as e:
            st.error(f"🚨 Unexpected error: {str(e)}")
            return None
    
    def _make_request_with_retry(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """
        Make HTTP request with retry logic
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            **kwargs: Additional request parameters
            
        Returns:
            API response or None on failure
        """
        url = self._get_full_url(endpoint)
        self._log_request(method, url, kwargs.get('json'))
        
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=self.timeout,
                    **kwargs
                )
                
                return self._handle_response(response, endpoint)
                
            except requests.exceptions.ConnectionError as e:
                if attempt < self.retry_attempts - 1:
                    st.warning(f"⚠️ Connection failed, retrying... (attempt {attempt + 1}/{self.retry_attempts})")
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    st.error(f"🔌 Failed to connect after {self.retry_attempts} attempts")
                    return None
                    
            except Exception as e:
                st.error(f"🚨 Request failed: {str(e)}")
                return None
        
        return None
    
    def get(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """
        Make GET request
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            API response data
        """
        return self._make_request_with_retry("GET", endpoint, params=params)
    
    def post(self, endpoint: str, json_data: Dict = None, files=None) -> Optional[Dict]:
        """
        Make POST request
        
        Args:
            endpoint: API endpoint path
            json_data: JSON payload
            files: File uploads
            
        Returns:
            API response data
        """
        if files:
            # For file uploads, don't send JSON and let requests handle content-type
            return self._make_request_with_retry("POST", endpoint, files=files)
        else:
            return self._make_request_with_retry("POST", endpoint, json=json_data)
    
    def put(self, endpoint: str, json_data: Dict = None) -> Optional[Dict]:
        """Make PUT request"""
        return self._make_request_with_retry("PUT", endpoint, json=json_data)
    
    def delete(self, endpoint: str) -> Optional[Dict]:
        """Make DELETE request"""
        return self._make_request_with_retry("DELETE", endpoint)
    
    # =====================================
    # Health Check
    # =====================================
    
    def health_check(self) -> bool:
        """
        Check API health status
        
        Returns:
            True if API is healthy, False otherwise
        """
        try:
            response = self.get("/health")
            return response is not None and response.get("status") == "healthy"
        except:
            return False
    
    # =====================================
    # Data Upload Endpoints
    # =====================================
    
    def upload_csv(self, file_buffer, additional_params: Dict = None):
        """
        Upload CSV file to backend
        
        Args:
            file_buffer: File buffer object
            additional_params: Additional upload parameters
            
        Returns:
            Upload result data
        """
        files = {"file": file_buffer}
        if additional_params:
            files.update(additional_params)
        
        return self.post("/upload", files=files)
    
    def validate_data(self, validation_rules: Dict = None):
        """Validate uploaded data against business rules"""
        payload = {"rules": validation_rules} if validation_rules else {}
        return self.post("/validate", json_data=payload)
    
    # =====================================
    # Dashboard and Analytics Endpoints
    # =====================================
    
    def get_dashboard_data(self, date_range: Dict = None):
        """
        Get dashboard overview data
        
        Args:
            date_range: Optional date range filter
            
        Returns:
            Dashboard data including KPIs and charts
        """
        params = date_range if date_range else None
        return self.get("/dashboard-data", params=params)
    
    def get_kpi_summary(self):
        """Get key performance indicators summary"""
        return self.get("/kpi-summary")
    
    # =====================================
    # Customer Analysis Endpoints
    # =====================================
    
    def get_customer_patterns(self, analysis_type: str = "comprehensive"):
        """
        Get customer booking patterns
        
        Args:
            analysis_type: Type of pattern analysis to perform
            
        Returns:
            Customer pattern analysis data
        """
        params = {"type": analysis_type}
        return self.get("/customer-patterns", params=params)
    
    def get_rfm_analysis(self, segment_details: bool = True):
        """
        Get RFM customer segmentation
        
        Args:
            segment_details: Include detailed segment information
            
        Returns:
            RFM analysis results
        """
        params = {"details": segment_details}
        return self.get("/rfm-analysis", params=params)
    
    def get_customer_profile(self, customer_id: str):
        """Get detailed customer profile"""
        return self.get(f"/customer-profile/{customer_id}")
    
    def get_customer_segments(self):
        """Get customer segmentation overview"""
        return self.get("/customer-segments")
    
    # =====================================
    # Prediction and ML Endpoints
    # =====================================
    
    def get_predictions(self, prediction_type: str = "cancellation", 
                       days: int = 30, confidence_level: float = 0.95):
        """
        Get ML predictions
        
        Args:
            prediction_type: Type of prediction (cancellation, churn, booking_volume)
            days: Forecast horizon in days
            confidence_level: Prediction confidence level
            
        Returns:
            Prediction results with confidence intervals
        """
        if prediction_type == "booking_volume":
            params = {"days": days, "confidence": confidence_level}
            return self.get("/booking-predictions", params=params)
        else:
            payload = {
                "type": prediction_type,
                "forecast_days": days,
                "confidence": confidence_level
            }
            return self.post("/predictions", json_data=payload)
    
    def get_churn_analysis(self, risk_threshold: float = 0.5):
        """
        Get customer churn risk analysis
        
        Args:
            risk_threshold: Churn risk threshold for classification
            
        Returns:
            Churn analysis results
        """
        params = {"threshold": risk_threshold}
        return self.get("/churn-analysis", params=params)
    
    def get_model_performance(self):
        """Get ML model performance metrics"""
        return self.get("/model-performance")
    
    # =====================================
    # Recommendation Endpoints
    # =====================================
    
    def get_recommendations(self, recommendation_type: str = "comprehensive"):
        """
        Get AI-powered business recommendations
        
        Args:
            recommendation_type: Type of recommendations to generate
            
        Returns:
            Business recommendations with action items
        """
        params = {"type": recommendation_type}
        return self.get("/recommendations", params=params)
    
    def get_ai_analysis(self, analysis_type: str = "comprehensive"):
        """Get comprehensive AI analysis"""
        payload = {"analysis_type": analysis_type}
        return self.post("/ai-analysis", json_data=payload)
    
    # =====================================
    # Communication and Campaign Endpoints
    # =====================================
    
    def get_reminder_recommendations(self, urgency_level: str = "all"):
        """
        Get customer reminder recommendations
        
        Args:
            urgency_level: Filter by urgency (high, medium, low, all)
            
        Returns:
            Recommended customers for outreach
        """
        params = {"urgency": urgency_level}
        return self.get("/reminder-recommendations", params=params)
    
    def send_reminder(self, customer_id: str, message: str, 
                     channel: str = "email", schedule_time: str = None):
        """
        Send customer reminder
        
        Args:
            customer_id: Target customer ID
            message: Reminder message content
            channel: Communication channel (email, sms, push)
            schedule_time: Optional scheduled send time
            
        Returns:
            Send confirmation result
        """
        payload = {
            "customer_id": customer_id,
            "message": message,
            "channel": channel
        }
        
        if schedule_time:
            payload["schedule_time"] = schedule_time
        
        return self.post("/send-reminder", json_data=payload)
    
    def get_reminder_campaigns(self):
        """Get reminder campaign performance data"""
        return self.get("/reminder-campaigns")
    
    # =====================================
    # Temporal and Service Analysis
    # =====================================
    
    def get_temporal_patterns(self, pattern_type: str = "all"):
        """
        Get temporal booking patterns
        
        Args:
            pattern_type: Type of temporal analysis (hourly, daily, weekly, monthly, all)
            
        Returns:
            Temporal pattern analysis
        """
        params = {"type": pattern_type}
        return self.get("/temporal-patterns", params=params)
    
    def get_service_analytics(self, include_profitability: bool = True):
        """
        Get service-level analytics
        
        Args:
            include_profitability: Include profitability metrics
            
        Returns:
            Service performance analytics
        """
        params = {"profitability": include_profitability}
        return self.get("/service-analytics", params=params)
    
    # =====================================
    # Export and Reporting Endpoints
    # =====================================
    
    def export_data(self, export_type: str, data_filter: Dict = None, 
                   format_type: str = "csv"):
        """
        Export data in various formats
        
        Args:
            export_type: Type of data to export
            data_filter: Optional data filters
            format_type: Export format (csv, xlsx, json)
            
        Returns:
            Export data or download link
        """
        payload = {
            "export_type": export_type,
            "format": format_type
        }
        
        if data_filter:
            payload["filters"] = data_filter
        
        return self.post("/export", json_data=payload)
    
    def generate_report(self, report_type: str, parameters: Dict = None):
        """Generate comprehensive business report"""
        payload = {
            "report_type": report_type,
            "parameters": parameters or {}
        }
        return self.post("/generate-report", json_data=payload)
    
    # =====================================
    # Utility Methods
    # =====================================
    
    def get_data_summary(self):
        """Get data summary and statistics"""
        return self.get("/data-summary")
    
    def clear_cache(self):
        """Clear server-side cache"""
        return self.post("/clear-cache")
    
    def get_system_status(self):
        """Get system status and metrics"""
        return self.get("/system-status")
    
    def __del__(self):
        """Cleanup when client is destroyed"""
        if hasattr(self, 'session'):
            self.session.close()
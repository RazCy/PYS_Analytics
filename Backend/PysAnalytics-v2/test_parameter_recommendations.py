#!/usr/bin/env python3
"""
Test script for parameter-based recommendation generation.
"""

import requests
import json
from datetime import datetime, timedelta

# API Configuration
BASE_URL = "http://localhost:5000/api"
AUTH_TOKEN = "your-jwt-token-here"  # Replace with actual token

def test_basic_recommendations():
    """Test basic GET recommendations."""
    print("🔍 Testing basic recommendations...")
    
    headers = {"X-Auth-Token": AUTH_TOKEN}
    response = requests.get(f"{BASE_URL}/recommendations", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Basic recommendations: {data['summary']['total_recommendations']} recommendations generated")
        return True
    else:
        print(f"❌ Basic recommendations failed: {response.status_code} - {response.text}")
        return False

def test_parameter_recommendations():
    """Test parameter-based recommendations."""
    print("\n🎯 Testing parameter-based recommendations...")
    
    # Test 1: Focus on critical issues only
    print("\n📋 Test 1: Critical issues only")
    critical_params = {
        "priority_levels": ["critical"],
        "focus_areas": ["cancellation", "customer_retention"],
        "time_horizon": "short_term",
        "min_impact_threshold": 0.2
    }
    
    headers = {"X-Auth-Token": AUTH_TOKEN, "Content-Type": "application/json"}
    response = requests.post(f"{BASE_URL}/recommendations", 
                           headers=headers, 
                           json=critical_params)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Critical recommendations: {data['summary']['critical_issues']} critical issues found")
    else:
        print(f"❌ Critical recommendations failed: {response.status_code} - {response.text}")
    
    # Test 2: Revenue optimization for high-value customers
    print("\n💰 Test 2: Revenue optimization")
    revenue_params = {
        "focus_areas": ["revenue"],
        "customer_segments": ["high_value"],
        "time_horizon": "medium_term",
        "min_impact_threshold": 0.3,
        "include_ml_predictions": True
    }
    
    response = requests.post(f"{BASE_URL}/recommendations", 
                           headers=headers, 
                           json=revenue_params)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Revenue recommendations: {data['summary']['high_priority_items']} high-priority items")
    else:
        print(f"❌ Revenue recommendations failed: {response.status_code} - {response.text}")
    
    # Test 3: Advanced recommendations with full validation
    print("\n🚀 Test 3: Advanced recommendations with validation")
    advanced_params = {
        "recommendation_type": "comprehensive",
        "focus_areas": ["cancellation", "revenue", "operational"],
        "priority_levels": ["critical", "high_priority", "opportunities"],
        "time_horizon": "short_term",
        "customer_segments": ["high_value", "at_risk"],
        "min_impact_threshold": 0.15,
        "include_ai_insights": True,
        "include_ml_predictions": True,
        "custom_filters": {
            "date_range": {
                "start_date": "2024-01-01",
                "end_date": "2024-12-31"
            },
            "activity_types": ["Football", "Cricket", "Tennis"]
        }
    }
    
    response = requests.post(f"{BASE_URL}/recommendations/advanced", 
                           headers=headers, 
                           json=advanced_params)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Advanced recommendations: {data['summary']['total_recommendations']} total recommendations")
        print(f"   - Critical: {data['summary']['critical_issues']}")
        print(f"   - High Priority: {data['summary']['high_priority_items']}")
        print(f"   - Opportunities: {data['summary']['growth_opportunities']}")
        print(f"   - Estimated Impact: ₹{data['summary']['estimated_revenue_impact']:.0f}")
    else:
        print(f"❌ Advanced recommendations failed: {response.status_code} - {response.text}")

def test_parameter_validation():
    """Test parameter validation."""
    print("\n🔍 Testing parameter validation...")
    
    # Test invalid parameters
    invalid_params = {
        "priority_levels": ["invalid_priority"],
        "min_impact_threshold": 1.5,  # Invalid: should be 0.0-1.0
        "time_horizon": "invalid_horizon"
    }
    
    headers = {"X-Auth-Token": AUTH_TOKEN, "Content-Type": "application/json"}
    response = requests.post(f"{BASE_URL}/recommendations/advanced", 
                           headers=headers, 
                           json=invalid_params)
    
    if response.status_code == 400:
        print("✅ Parameter validation working correctly")
        error_data = response.json()
        print(f"   Error: {error_data.get('message', 'Unknown error')}")
    else:
        print(f"❌ Parameter validation failed: Expected 400, got {response.status_code}")

def main():
    """Run all tests."""
    print("🧪 Testing Parameter-Based Recommendations")
    print("=" * 50)
    
    # Check if API is running
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ API is not running. Please start the server first.")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Please start the server first.")
        return
    
    # Run tests
    test_basic_recommendations()
    test_parameter_recommendations()
    test_parameter_validation()
    
    print("\n" + "=" * 50)
    print("✅ Testing completed!")

if __name__ == "__main__":
    main()

"""
Test cases for the Analytics API.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from src.analytics_api.main import app


@pytest.fixture
def client():
    """Create test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_data():
    """Create sample booking data for testing."""
    data = {
        'CustomerName': ['John Doe', 'Jane Smith', 'John Doe', 'Bob Johnson'],
        'BookingStatus': ['CONFIRMED', 'CANCELLED', 'CONFIRMED', 'REVERSED'],
        'Activity': ['Tennis', 'Swimming', 'Tennis', 'Gym'],
        'BookingAmount': [100.0, 150.0, 120.0, 80.0],
        'PersonCount': [1, 2, 1, 1],
        'PaymentMode': ['CARD', 'CASH', 'ONLINE', 'UPI'],
        'BookedForDate': [
            datetime.now().strftime('%Y-%m-%d'),
            (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
            (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
        ],
        'BookingTimeStamp': [
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'),
            (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
            (datetime.now() - timedelta(hours=3)).strftime('%Y-%m-%d %H:%M:%S')
        ]
    }
    return pd.DataFrame(data)


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'


def test_upload_data(client, sample_data):
    """Test data upload endpoint."""
    # Convert DataFrame to CSV string
    csv_data = sample_data.to_csv(index=False)
    
    response = client.post('/api/upload', 
                          data={'file': (csv_data, 'test.csv')},
                          content_type='multipart/form-data')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert data['rows_processed'] == 4


def test_dashboard_data_without_upload(client):
    """Test dashboard data endpoint without uploaded data."""
    response = client.get('/api/dashboard-data')
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data


def test_dashboard_data_with_upload(client, sample_data):
    """Test dashboard data endpoint with uploaded data."""
    # Generate test JWT token
    import jwt
    from datetime import datetime, timedelta
    
    SECRET_KEY = "COEUZ#username#ARSMVS_CRICKET"
    ALGORITHM = "HS256"
    
    payload = {
        'user_id': '12345',
        'username': 'testuser',
        'user_email': 'test@example.com',
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=1)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    # Upload data first
    csv_data = sample_data.to_csv(index=False)
    from io import BytesIO
    client.post('/api/upload', 
                data={'file': (BytesIO(csv_data.encode()), 'test.csv')},
                content_type='multipart/form-data',
                headers={'X-Auth-Token': token})
    
    # Get dashboard data
    response = client.get('/api/dashboard-data', headers={'X-Auth-Token': token})
    assert response.status_code == 200
    data = response.get_json()
    assert 'total_bookings' in data
    assert data['total_bookings'] == 4
    
    # Verify patterns data is included
    assert 'patterns' in data
    assert 'daily_bookings' in data['patterns']
    assert 'monthly_bookings' in data['patterns']
    assert 'top_activities' in data
    assert 'monthly_trend' in data
    
    # Verify monthly growth metrics are included
    assert 'total_revenue_growth' in data
    assert 'total_bookings_growth' in data
    assert 'avg_booking_value_growth' in data
    assert 'conversion_rate_growth' in data
    assert 'current_month' in data
    assert 'previous_month' in data
    assert 'current_month_metrics' in data
    assert 'previous_month_metrics' in data


def test_recent_bookings_without_upload(client):
    """Test recent bookings endpoint without uploaded data."""
    response = client.get('/api/recent-bookings')
    assert response.status_code == 401  # Requires authentication


def test_recent_bookings_with_upload(client, sample_data):
    """Test recent bookings endpoint with uploaded data."""
    # Generate test JWT token
    import jwt
    from datetime import datetime, timedelta
    
    SECRET_KEY = "COEUZ#username#ARSMVS_CRICKET"
    ALGORITHM = "HS256"
    
    payload = {
        'user_id': '12345',
        'username': 'testuser',
        'user_email': 'test@example.com',
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=1)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    # Upload data first
    csv_data = sample_data.to_csv(index=False)
    from io import BytesIO
    client.post('/api/upload', 
                data={'file': (BytesIO(csv_data.encode()), 'test.csv')},
                content_type='multipart/form-data',
                headers={'X-Auth-Token': token})
    
    # Get recent bookings
    response = client.get('/api/recent-bookings', headers={'X-Auth-Token': token})
    assert response.status_code == 200
    data = response.get_json()
    
    # Verify response structure
    assert 'recent_bookings' in data
    assert 'total_count' in data
    assert 'total_bookings' in data
    assert 'message' in data
    
    # Verify we get the expected number of bookings (should be 4 from sample data)
    assert data['total_count'] == 4
    assert data['total_bookings'] == 4
    assert len(data['recent_bookings']) == 4
    
    # Verify booking structure
    booking = data['recent_bookings'][0]
    required_fields = [
        'customer_name', 'booking_status', 'activity', 'booking_amount',
        'person_count', 'payment_mode', 'booked_for_date', 'booking_timestamp',
        'lead_time_days', 'is_cancelled'
    ]
    for field in required_fields:
        assert field in booking


def test_vendors_without_auth(client):
    """Test vendors endpoint without authentication."""
    response = client.get('/api/vendors')
    assert response.status_code == 401  # Requires authentication


def test_vendor_by_id_without_auth(client):
    """Test vendor by ID endpoint without authentication."""
    response = client.get('/api/vendors/test-vendor-id')
    assert response.status_code == 401  # Requires authentication


def test_all_vendors_without_auth(client):
    """Test all vendors endpoint without authentication."""
    response = client.get('/api/vendors/all')
    assert response.status_code == 401  # Requires authentication


def test_customer_patterns_without_upload(client):
    """Test customer patterns endpoint without uploaded data."""
    response = client.get('/api/customer-patterns')
    assert response.status_code == 400


def test_rfm_analysis_without_upload(client):
    """Test RFM analysis endpoint without uploaded data."""
    response = client.get('/api/rfm-analysis')
    assert response.status_code == 400


def test_predictions_without_upload(client):
    """Test predictions endpoint without uploaded data."""
    response = client.post('/api/predictions', 
                          json={'type': 'cancellation'})
    assert response.status_code == 400


def test_recommendations_without_upload(client):
    """Test recommendations endpoint without uploaded data."""
    response = client.get('/api/recommendations')
    assert response.status_code == 400


def test_ai_analysis_without_upload(client):
    """Test AI analysis endpoint without uploaded data."""
    response = client.post('/api/ai-analysis', 
                          json={'analysis_type': 'comprehensive'})
    assert response.status_code == 400


def test_invalid_prediction_type(client, sample_data):
    """Test predictions with invalid prediction type."""
    # Upload data first
    csv_data = sample_data.to_csv(index=False)
    client.post('/api/upload', 
                data={'file': (csv_data, 'test.csv')},
                content_type='multipart/form-data')
    
    # Test invalid prediction type
    response = client.post('/api/predictions', 
                          json={'type': 'invalid_type'})
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data


def test_upload_invalid_file_type(client):
    """Test upload with invalid file type."""
    response = client.post('/api/upload', 
                          data={'file': (b'content', 'test.txt')},
                          content_type='multipart/form-data')
    assert response.status_code == 400
    data = response.get_json()
    assert 'success' in data
    assert data['success'] is False

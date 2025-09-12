# Analytics API v2.0

A comprehensive, AI-powered analytics API for booking data analysis with machine learning predictions and business intelligence insights.

## 🚀 Features

- **Data Processing**: Advanced preprocessing with pattern analysis and feature engineering
- **Machine Learning**: Multiple ML models for predictions (cancellation, churn, repeat bookings)
- **AI Analytics**: OpenAI-powered business insights and recommendations
- **Customer Segmentation**: RFM analysis with behavioral patterns
- **Real-time Predictions**: RESTful API for real-time analytics
- **Comprehensive Reporting**: Detailed business intelligence and actionable insights

## 📁 Project Structure

```
PysAnalytics-v2/
├── src/
│   └── analytics_api/
│       ├── api/                    # API routes and endpoints
│       │   ├── __init__.py
│       │   └── routes.py
│       ├── core/                   # Core functionality
│       │   ├── __init__.py
│       │   ├── app.py             # Flask app factory
│       │   ├── config.py          # Configuration management
│       │   ├── exceptions.py      # Custom exceptions
│       │   └── logging.py         # Logging configuration
│       ├── models/                 # Data models and schemas
│       │   ├── __init__.py
│       │   └── booking.py
│       ├── services/               # Business logic services
│       │   ├── __init__.py
│       │   ├── data_analyzer.py   # Data analysis service
│       │   ├── ml_service.py      # Machine learning service
│       │   └── ai_service.py      # AI analytics service
│       ├── utils/                  # Utility functions
│       │   └── __init__.py
│       ├── __init__.py
│       └── main.py                # Application entry point
├── tests/                          # Test files
├── docs/                          # Documentation
├── config/                        # Configuration files
├── requirements.txt               # Python dependencies
├── setup.py                      # Package setup
├── main.py                       # Main entry point
└── README.md                     # This file
```

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd PysAnalytics-v2
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## ⚙️ Configuration

Create a `.env` file in the root directory with the following variables:

```env
# API Configuration
API_TITLE=Analytics API
API_VERSION=2.0.0
DEBUG=False
HOST=0.0.0.0
PORT=5000

# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
AI_MODEL=gpt-3.5-turbo

# CORS Configuration
CORS_ORIGINS=["*"]

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/analytics_api.log

# File Upload
MAX_FILE_SIZE=52428800  # 50MB
ALLOWED_EXTENSIONS=[".csv", ".xlsx", ".xls"]

# ML Configuration
MODEL_RETRAIN_THRESHOLD=100
PREDICTION_CONFIDENCE_THRESHOLD=0.7
```

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### Health Check
```http
GET /api/health
```

#### Data Upload
```http
POST /api/upload
Content-Type: multipart/form-data

file: <csv_file>
```

#### Dashboard Data
```http
GET /api/dashboard-data
```

#### Customer Patterns
```http
GET /api/customer-patterns
```

#### RFM Analysis
```http
GET /api/rfm-analysis
```

#### Predictions
```http
POST /api/predictions
Content-Type: application/json

{
  "type": "cancellation|repeat_booking|churn|payment_abandonment|explicit_cancellation"
}
```

#### AI Recommendations
```http
GET /api/recommendations
```

#### Advanced AI Recommendations (with parameters)
```http
POST /api/recommendations/advanced
Content-Type: application/json

{
  "recommendation_type": "comprehensive",
  "focus_areas": ["cancellation", "revenue", "customer_retention"],
  "priority_levels": ["critical", "high_priority", "opportunities"],
  "time_horizon": "short_term",
  "customer_segments": ["high_value", "at_risk"],
  "min_impact_threshold": 0.2,
  "include_ai_insights": true,
  "include_ml_predictions": true,
  "custom_filters": {
    "date_range": {
      "start_date": "2024-01-01",
      "end_date": "2024-12-31"
    },
    "activity_types": ["Football", "Cricket", "Tennis"],
    "customer_segments": ["high_value", "at_risk"]
  }
}
```

#### AI Analysis
```http
POST /api/ai-analysis
Content-Type: application/json

{
  "analysis_type": "comprehensive|patterns|revenue|customer_behavior"
}
```

#### Customer Recommendations
```http
GET /api/customer-recommendations
```

#### Reminder Recommendations
```http
GET /api/reminder-recommendations
```

#### Comprehensive Customer Analysis
```http
GET /api/customers/comprehensive-analysis
```

Returns detailed analysis for all distinct customers including:
- Complete customer profiles with all booking records
- All prediction types (cancellation, churn, repeat booking, etc.)
- Customer segmentation and risk scoring
- Personalized recommendations
- AI insights and behavioral patterns

## 🌐 CORS Configuration

The API is configured to handle Cross-Origin Resource Sharing (CORS) requests from all domains.

### CORS Settings

- **Origins**: `*` (all domains allowed)
- **Methods**: `GET`, `POST`, `PUT`, `DELETE`, `OPTIONS`
- **Headers**: `Content-Type`, `Authorization`, `X-Auth-Token`, `X-Requested-With`
- **Credentials**: Supported
- **Max Age**: 3600 seconds

### Environment Variables

You can customize CORS settings using environment variables:

```bash
# CORS Configuration
CORS_ORIGINS=["*"]  # or specific domains: ["https://example.com", "https://app.example.com"]
CORS_METHODS=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
CORS_ALLOW_HEADERS=["Content-Type", "Authorization", "X-Auth-Token", "X-Requested-With"]
CORS_SUPPORTS_CREDENTIALS=true
CORS_MAX_AGE=3600
```

### Testing CORS

Use the provided test script to verify CORS configuration:

```bash
python test_cors.py
```

## 🔐 Authentication

The API uses JWT tokens for authentication. Include the token in the X-Auth-Token header:

```bash
curl -H "X-Auth-Token: <your-jwt-token>" http://localhost:5000/api/health
```

### Token Extraction Priority

The API extracts JWT tokens in the following order:
1. **X-Auth-Token header** (Primary method)
2. **Authorization header** (Fallback: `Bearer <token>`)
3. **Query parameter** (Testing only: `?token=<token>`)

### Testing Authentication

Use the provided test script to verify authentication:

```bash
python test_auth.py
```

## 🔧 Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
```

### Linting
```bash
flake8 src/
```

### Type Checking
```bash
mypy src/
```

## 🎯 Parameter-Based Recommendations

The analytics API now supports **auto-generated recommendations based on request parameters**, allowing you to customize the analysis and get targeted insights.

### Available Parameters

| Parameter | Type | Description | Options |
|-----------|------|-------------|---------|
| `recommendation_type` | string | Type of analysis | `comprehensive`, `patterns`, `revenue`, `customer_behavior` |
| `focus_areas` | array | Specific areas to analyze | `cancellation`, `revenue`, `customer_retention`, `operational` |
| `priority_levels` | array | Priority levels to include | `critical`, `high_priority`, `opportunities`, `operational`, `strategic` |
| `time_horizon` | string | Implementation timeline | `short_term`, `medium_term`, `long_term` |
| `customer_segments` | array | Customer groups to focus on | `high_value`, `at_risk`, `new_customers`, `repeat_customers` |
| `min_impact_threshold` | float | Minimum expected impact (0.0-1.0) | Any value between 0.0 and 1.0 |
| `include_ai_insights` | boolean | Include AI-powered insights | `true`, `false` |
| `include_ml_predictions` | boolean | Include ML-based predictions | `true`, `false` |
| `custom_filters` | object | Custom data filters | See below |

### Custom Filters

```json
{
  "custom_filters": {
    "date_range": {
      "start_date": "2024-01-01",
      "end_date": "2024-12-31"
    },
    "activity_types": ["Football", "Cricket", "Tennis"],
    "customer_segments": ["high_value", "at_risk"]
  }
}
```

### Example Use Cases

#### 1. Focus on Critical Issues Only
```json
{
  "priority_levels": ["critical"],
  "focus_areas": ["cancellation", "customer_retention"],
  "time_horizon": "short_term"
}
```

#### 2. Revenue Optimization for High-Value Customers
```json
{
  "focus_areas": ["revenue"],
  "customer_segments": ["high_value"],
  "time_horizon": "medium_term",
  "min_impact_threshold": 0.3
}
```

#### 3. Operational Improvements
```json
{
  "focus_areas": ["operational"],
  "priority_levels": ["opportunities"],
  "time_horizon": "long_term",
  "custom_filters": {
    "activity_types": ["Football", "Cricket"]
  }
}
```

### Response Format

The API returns recommendations with:
- **Summary**: Key metrics and impact estimates
- **Categorized Recommendations**: Grouped by priority and focus area
- **Prioritized List**: All recommendations sorted by priority score
- **Request Parameters**: Echo of the parameters used for generation

## 👥 Comprehensive Customer Analysis

The API provides a powerful comprehensive customer analysis feature that analyzes all customers and returns distinct customers with their complete booking history and analysis.

### Key Features

- **Distinct Customers Only**: Returns each unique customer once with complete analysis
- **All Booking Records**: Includes every booking record for each customer
- **Complete Analysis**: Comprehensive customer profiling with behavioral insights
- **Multiple Predictions**: All prediction types for each customer
- **Risk Assessment**: Individual risk scoring and customer segmentation
- **Personalized Recommendations**: Customer-specific actionable recommendations

### Customer Analysis Includes

| Field | Description |
|-------|-------------|
| `customer_name` | Customer identifier |
| `total_bookings` | Total number of bookings |
| `total_spent` | Total amount spent |
| `avg_booking_value` | Average booking value |
| `customer_tenure_days` | Days since first booking |
| `booking_frequency` | Bookings per month |
| `cancellation_rate` | Cancellation rate percentage |
| `customer_segment` | Segment classification (Champion, Loyal, At Risk, etc.) |
| `risk_score` | Overall risk score (0.0-1.0) |
| `preferred_activities` | Activity preferences with counts |
| `preferred_days` | Preferred booking days |
| `preferred_payment_modes` | Payment method preferences |
| `all_booking_records` | Complete list of all booking records |

### Customer Segments

- **Champion**: High value, frequent, low cancellation rate
- **Loyal**: Regular customers with good retention
- **Potential Loyalist**: Good frequency, moderate cancellation
- **New Customer**: Recent customers with few bookings
- **At Risk**: High cancellation rate, declining engagement
- **Need Attention**: Requires intervention to improve

### Response Format

```json
{
  "summary": {
    "total_customers": 150,
    "total_bookings": 1250,
    "total_revenue": 125000.00,
    "customer_segment_distribution": {
      "Champion": 25,
      "Loyal": 45,
      "At Risk": 15
    },
    "risk_distribution": {
      "high_risk": 20,
      "medium_risk": 50,
      "low_risk": 80
    }
  },
  "customers": [
    {
      "customer_analysis": { /* Complete customer profile */ },
      "predictions": { /* All prediction types */ },
      "ai_insights": { /* AI-generated insights */ },
      "recommendations": [ /* Personalized recommendations */ ]
    }
  ]
}
```

## 📊 Data Requirements

The API expects CSV files with the following columns:

- `CustomerName`: Customer identifier
- `BookingStatus`: Booking status (CONFIRMED, CANCELLED, REVERSED, PENDING)
- `Activity`: Activity type
- `BookingAmount`: Booking amount (numeric)
- `PersonCount`: Number of persons (integer)
- `PaymentMode`: Payment method (CASH, CARD, ONLINE, UPI, WALLET)
- `BookedForDate`: Date for which booking is made (YYYY-MM-DD)
- `BookingTimeStamp`: When booking was made (YYYY-MM-DD HH:MM:SS)

## 🤖 AI Features

### OpenAI Integration
- Comprehensive business analysis
- Customer-specific recommendations
- Pattern recognition and insights
- Natural language reporting

### Machine Learning Models
- **Cancellation Prediction**: Predicts likelihood of booking cancellations
- **Churn Risk Analysis**: Identifies customers at risk of churning
- **Repeat Booking Prediction**: Forecasts repeat booking probability
- **Payment Abandonment**: Predicts payment abandonment likelihood

## 📈 Business Intelligence

### RFM Analysis
- **Recency**: Days since last booking
- **Frequency**: Number of total bookings
- **Monetary**: Total amount spent
- **Customer Segmentation**: Champions, Loyal Customers, At Risk, etc.

### Pattern Analysis
- Temporal patterns (hourly, daily, monthly, seasonal)
- Service popularity and preferences
- Lead time analysis
- Weekend vs weekday patterns

### Recommendations Engine
- Critical issues requiring immediate attention
- High-priority improvements
- Growth opportunities
- Operational optimizations
- Strategic planning insights

## 🚀 Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ ./src/
COPY main.py .

EXPOSE 5000
CMD ["python", "main.py"]
```

### Production Considerations
- Use a production WSGI server (Gunicorn, uWSGI)
- Set up proper logging and monitoring
- Configure environment variables securely
- Use a production database for data persistence
- Implement proper error handling and rate limiting

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation in the `docs/` folder

## 🔄 Version History

- **v2.0.0**: Complete restructure with proper architecture, enhanced AI features, and comprehensive business intelligence
- **v1.0.0**: Initial version with basic analytics functionality

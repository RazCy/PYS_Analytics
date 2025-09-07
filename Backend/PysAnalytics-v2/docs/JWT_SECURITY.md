# JWT Security Implementation

This document describes the JWT token validation security implementation for the Analytics API.

## Overview

The Analytics API now includes comprehensive JWT token validation security that:

1. **Validates JWT tokens** using configurable secret keys
2. **Extracts customer IDs** from token payloads
3. **Validates tokens against database** (mobAppTokens table)
4. **Provides authentication middleware** for protecting endpoints
5. **Logs all authentication events** for audit purposes

## Architecture

### Components

1. **JWTService** (`src/analytics_api/services/jwt_service.py`)
   - Parses and validates JWT tokens
   - Extracts customer IDs from token payloads
   - Handles token creation and validation

2. **UserService** (`src/analytics_api/services/user_service.py`)
   - Validates tokens against database
   - Manages customer information
   - Handles audit logging

3. **AuthMiddleware** (`src/analytics_api/core/auth.py`)
   - Provides decorators for endpoint protection
   - Manages authentication flow
   - Handles error responses

4. **Database Models** (`src/analytics_api/models/database.py`)
   - `MobAppToken` - Token storage and validation
   - `Customer` - Customer information
   - `AuditLog` - Authentication event logging

## Configuration

### Environment Variables

```env
# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Database Configuration
DATABASE_URL=mysql+pymysql://user:password@your-aws-mysql-host.amazonaws.com:3306/analytics_db
# OR individual settings:
DB_HOST=your-aws-mysql-host.amazonaws.com
DB_PORT=3306
DB_NAME=analytics_db
DB_USER=analytics_user
DB_PASSWORD=your_password

# User Service (Optional)
USER_SERVICE_URL=http://user-service:8080
USER_SERVICE_TIMEOUT=30
```

### Database Schema

The implementation expects the following database tables:

#### mobAppTokens Table
```sql
CREATE TABLE mobAppTokens (
    userId BIGINT NOT NULL,
    tokenId VARCHAR(255) PRIMARY KEY,
    userName VARCHAR(255),
    mobToken VARCHAR(1000) UNIQUE NOT NULL,
    createdTime DATETIME NOT NULL,
    expiryTime DATETIME NOT NULL,
    notificationId VARCHAR(255)
);

CREATE INDEX idx_user_token ON mobAppTokens (userId, mobToken);
CREATE INDEX idx_token_expiry ON mobAppTokens (mobToken, expiryTime);
CREATE INDEX idx_user_expiry ON mobAppTokens (userId, expiryTime);
```

#### users Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,
    username VARCHAR(200) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    extra_data TEXT
);
```

#### audit_logs Table
```sql
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    token_id INTEGER,
    action VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    extra_data TEXT
);
```

## API Usage

### Authentication Endpoints

#### 1. Validate Token
```http
POST /api/auth/validate
X-Auth-Token: <jwt_token>
```

**Response (Success):**
```json
{
    "valid": true,
    "user_id": "user123",
    "username": "john_doe",
    "user_email": "john@example.com",
    "token_info": {
        "user_id": "user123",
        "issued_at": "2025-09-04T10:00:00",
        "expires_at": "2025-09-05T10:00:00",
        "time_until_expiry_seconds": 86400,
        "is_expired": false
    }
}
```

**Response (Error):**
```json
{
    "valid": false,
    "error": "Token validation failed",
    "message": "Token has expired"
}
```

#### 2. Get User Info
```http
GET /api/auth/user-info
X-Auth-Token: <jwt_token>
```

**Response:**
```json
{
    "user_id": "user123",
    "username": "john_doe",
    "user_email": "john@example.com",
    "token_info": { ... }
}
```

### Protected Endpoints

All analytics endpoints now require authentication using the X-Auth-Token header:

```http
# Upload data
POST /api/upload
X-Auth-Token: <jwt_token>
Content-Type: multipart/form-data

# Get dashboard data
GET /api/dashboard-data
X-Auth-Token: <jwt_token>

# Get predictions
POST /api/predictions
X-Auth-Token: <jwt_token>
Content-Type: application/json
{"type": "cancellation"}
```

### Error Responses

#### 401 Unauthorized
```json
{
    "error": "Authentication required",
    "message": "JWT token not provided"
}
```

#### 401 Token Validation Failed
```json
{
    "error": "Authentication failed",
    "message": "Invalid or expired token"
}
```

#### 500 Authentication Error
```json
{
    "error": "Authentication error",
    "message": "Token parsing failed",
    "details": {
        "error_type": "parsing_error",
        "error": "Invalid token format"
    }
}
```

## Token Extraction

The API extracts JWT tokens from requests in the following priority order:

1. **X-Auth-Token header** (Primary method)
   ```http
   X-Auth-Token: <jwt_token>
   ```

2. **Authorization header** (Fallback)
   ```http
   Authorization: Bearer <jwt_token>
   ```

3. **Query parameter** (Testing only)
   ```
   GET /api/endpoint?token=<jwt_token>
   ```

## JWT Token Format

The API expects JWT tokens with the following structure:

### Header
```json
{
    "alg": "HS256",
    "typ": "JWT"
}
```

### Payload
```json
{
    "user_id": "user123",
    "iat": 1693843200,
    "exp": 1693929600,
    "iss": "analytics-api",
    "aud": "analytics-client"
}
```

### Supported User ID Claims
The service looks for user ID in the following order:
1. `user_id`
2. `userId`
3. `sub` (standard JWT subject claim)
4. `customer_id`
5. `customerId`

## Security Features

### 1. Token Validation
- **Signature verification** using secret key
- **Expiration checking** against current time
- **Structure validation** for required claims
- **Database validation** against stored tokens

### 2. Database Security
- **Token storage** with expiration tracking
- **Active status** checking
- **Last used** timestamp updates
- **Audit logging** for all authentication events

### 3. Error Handling
- **Detailed error messages** for debugging
- **Security logging** for monitoring
- **Graceful degradation** when database is unavailable
- **Rate limiting** protection (can be added)

### 4. Audit Trail
All authentication events are logged with:
- Customer ID
- Action performed
- Success/failure status
- IP address
- User agent
- Timestamp
- Error messages (if any)

## Implementation Details

### Decorators

#### @require_auth
Protects endpoints that require authentication:
```python
@api_bp.route('/protected')
@require_auth
def protected_endpoint():
    customer_id = g.customer_id
    return jsonify({'message': 'Access granted'})
```

#### @optional_auth
Allows optional authentication:
```python
@api_bp.route('/optional')
@optional_auth
def optional_endpoint():
    if hasattr(g, 'customer_info'):
        # Token was provided and validated
        customer_id = g.customer_info['customer_id']
    else:
        # No token provided
        pass
```

### Helper Functions

```python
from ..core.auth import get_current_user_id, get_current_user

# Get current user ID
user_id = get_current_user_id()

# Get full user info
user_info = get_current_user()
```

## Testing

### Test Token Creation
```python
from src.analytics_api.services.jwt_service import JWTService

jwt_service = JWTService()
token = jwt_service.create_token("user123")
```

### Test Token Validation
```python
from src.analytics_api.core.auth import auth_middleware

token = "your-jwt-token-here"
user_info = auth_middleware.validate_token(token)
```

## Monitoring and Maintenance

### Database Maintenance
- **Cleanup expired tokens** regularly
- **Monitor audit logs** for suspicious activity
- **Backup token data** for recovery

### Security Monitoring
- **Track failed authentication** attempts
- **Monitor token usage** patterns
- **Alert on unusual activity**

### Performance Optimization
- **Index optimization** for token lookups
- **Connection pooling** for database
- **Caching** for frequently accessed data

## Troubleshooting

### Common Issues

1. **"Token not found" error**
   - Check if token exists in mobAppTokens table
   - Verify token is active and not expired

2. **"Customer not found" error**
   - Check if customer exists in customers table
   - Verify customer is active

3. **"Database connection failed" error**
   - Check database configuration
   - Verify database server is running
   - Check network connectivity

4. **"Invalid token format" error**
   - Verify JWT token structure
   - Check secret key configuration
   - Ensure proper algorithm is used

### Debug Mode
Enable debug logging to see detailed authentication flow:
```env
LOG_LEVEL=DEBUG
```

## Migration Guide

### From Unauthenticated to Authenticated API

1. **Update client applications** to include JWT tokens in requests
2. **Configure JWT secret key** in environment variables
3. **Set up database** with required tables
4. **Test authentication flow** with sample tokens
5. **Monitor logs** for any issues

### Database Migration
```sql
-- Create tables (run this once)
-- See database schema section above

-- Migrate existing data if needed
-- Add any custom indexes
-- Set up monitoring
```

This JWT security implementation provides enterprise-grade authentication for the Analytics API while maintaining flexibility and ease of use.

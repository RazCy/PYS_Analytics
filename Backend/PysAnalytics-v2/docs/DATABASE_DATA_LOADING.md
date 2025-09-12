# Database Data Loading

## Overview

The Analytics API now supports loading data directly from the database instead of requiring CSV file uploads. This provides real-time access to booking data and eliminates the need for manual data uploads.

## New Endpoints

### 1. Load Database Data

**Endpoint:** `POST /api/load-database-data`

**Description:** Load booking data from database for the current user session.

**Request Body:**
```json
{
  "vendor_id": "optional_vendor_id"  // If not provided, loads all data
}
```

**Response:**
```json
{
  "success": true,
  "rows_processed": 909,
  "message": "Data loaded from database successfully",
  "data_source": "database",
  "vendor_id": "4",
  "upload_info": {
    "filename": "database_vendor_4",
    "upload_time": "2025-01-09T23:30:00",
    "rows_count": 909,
    "columns": ["CustomerName", "BookedForDate", ...],
    "data_source": "database"
  }
}
```

### 2. Database Information

**Endpoint:** `GET /api/database-info`

**Description:** Get information about available data in the database.

**Response:**
```json
{
  "database_connected": true,
  "available_vendors": [
    {
      "vendor_name": "4",
      "booking_count": 909
    }
  ],
  "data_summary": {
    "total_rows": 909,
    "columns": ["CustomerName", "BookedForDate", ...],
    "date_range": {
      "start": "2024-01-01T00:00:00",
      "end": "2024-12-31T23:59:59"
    },
    "vendors": ["4"]
  },
  "testing_mode": true,
  "database_type": "SQLite"
}
```

## Configuration

### Environment Variables

```bash
# For SQLite testing
export TESTING_MODE=true
export SQLITE_DB_PATH=pys_booking.db

# For MySQL production
export TESTING_MODE=false
export DB_HOST=your-mysql-host
export DB_USER=your-username
export DB_PASSWORD=your-password
export DB_NAME=your-database
```

### Database Schema

The system expects a `BookingView` table with the following columns:

**SQLite (Testing Mode):**
- Uses `VendorName` column for vendor filtering
- All columns as defined in the original schema

**MySQL (Production Mode):**
- Uses `vendor_id` column for vendor filtering
- All columns as defined in the original schema

## Usage Workflow

### 1. Load Data from Database

```bash
# Load all data
curl -X POST http://localhost:5000/api/load-database-data \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-jwt-token" \
  -d '{}'

# Load vendor-specific data
curl -X POST http://localhost:5000/api/load-database-data \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-jwt-token" \
  -d '{"vendor_id": "4"}'
```

### 2. Use Analytics Endpoints

After loading data, all existing analytics endpoints work the same way:

```bash
# Dashboard data
curl -X GET http://localhost:5000/api/dashboard-data \
  -H "X-Auth-Token: your-jwt-token"

# Recent bookings
curl -X GET http://localhost:5000/api/recent-bookings \
  -H "X-Auth-Token: your-jwt-token"

# AI analysis
curl -X POST http://localhost:5000/api/ai-analysis \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-jwt-token" \
  -d '{"analysis_type": "comprehensive"}'
```

## Key Features

### 1. **Dual Data Sources**
- **CSV Upload**: Traditional file-based data loading
- **Database Loading**: Real-time database data access

### 2. **Vendor Filtering**
- Load all data or filter by specific vendor
- Automatic vendor ID/name mapping based on database type

### 3. **Database Compatibility**
- **SQLite**: For testing and development
- **MySQL**: For production environments

### 4. **Session Management**
- Data is loaded into user sessions
- Same session-based analytics as CSV uploads
- Automatic ML model training after data loading

## Migration from CSV to Database

### Before (CSV-based):
```python
# 1. Upload CSV file
POST /api/upload
# 2. Use analytics endpoints
GET /api/dashboard-data
```

### After (Database-based):
```python
# 1. Load data from database
POST /api/load-database-data
# 2. Use analytics endpoints (same as before)
GET /api/dashboard-data
```

## Benefits

1. **Real-time Data**: Always access the latest data
2. **No File Management**: No need to upload/manage CSV files
3. **Vendor Filtering**: Load only relevant vendor data
4. **Consistent API**: Same analytics endpoints work with both data sources
5. **Performance**: Direct database access is faster than file processing

## Error Handling

### Common Errors

1. **No Data Available**
   ```json
   {
     "error": "No data available",
     "message": "Please load data first using /api/load-database-data or /api/upload endpoint",
     "status": "no_data"
   }
   ```

2. **Database Connection Failed**
   ```json
   {
     "success": false,
     "message": "Failed to load data from database",
     "error": "No data found or database connection failed"
   }
   ```

3. **Vendor Not Found**
   ```json
   {
     "success": false,
     "message": "Failed to load data from database",
     "error": "No data found for vendor_id: 999"
   }
   ```

## Testing

### Test Database Connection
```bash
curl -X GET http://localhost:5000/api/database-info
```

### Test Data Loading
```bash
curl -X POST http://localhost:5000/api/load-database-data \
  -H "Content-Type: application/json" \
  -d '{"vendor_id": "4"}'
```

### Test Analytics
```bash
curl -X GET http://localhost:5000/api/dashboard-data
```

## Implementation Details

### Services Added

1. **BookingDataService**: Handles database connections and data loading
2. **SessionManager**: Extended to support database data loading
3. **API Routes**: New endpoints for database operations

### Database Queries

**SQLite (Testing):**
```sql
SELECT * FROM BookingView WHERE VendorName = :vendor_name
```

**MySQL (Production):**
```sql
SELECT * FROM BookingView WHERE vendor_id = :vendor_id
```

### Data Processing

- Same preprocessing pipeline as CSV uploads
- Automatic data type conversion
- ML model training after data loading
- Session-based data storage

## Security Considerations

1. **Authentication Required**: All endpoints require valid JWT tokens
2. **Vendor Isolation**: Data is filtered by vendor ID
3. **SQL Injection Prevention**: Parameterized queries used
4. **Session Management**: Data is isolated per user session

## Performance Considerations

1. **Connection Pooling**: MySQL connections are pooled for efficiency
2. **Data Caching**: Data is cached in user sessions
3. **Lazy Loading**: Data is loaded only when requested
4. **Vendor Filtering**: Reduces data transfer and processing time

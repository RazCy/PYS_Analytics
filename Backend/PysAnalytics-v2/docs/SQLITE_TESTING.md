# SQLite Testing for Ask API

## Overview

The Ask API now supports SQLite testing mode, allowing you to test the natural language query functionality using a local SQLite database instead of the production MySQL database.

## Configuration

### Environment Variables

Set the following environment variables to enable SQLite testing:

```bash
export TESTING_MODE=true
export SQLITE_DB_PATH=pys_booking.db
```

### Configuration in Code

The testing mode is controlled by the `testing_mode` setting in `src/analytics_api/core/config.py`:

```python
# Testing Configuration
testing_mode: bool = Field(default=False, env="TESTING_MODE")
sqlite_db_path: str = Field(default="pys_booking.db", env="SQLITE_DB_PATH")
```

## Database Setup

### 1. Load Data into SQLite

Use the provided `loadData.py` script to load your CSV data into SQLite:

```python
import pandas as pd
import sqlite3

# 1. Read CSV data
df = pd.read_csv("xcel_data.csv")

# 2. Connect to SQLite (creates booking.db if not exists)
conn = sqlite3.connect("pys_booking.db")

# 3. Write DataFrame to SQLite
df.to_sql("BookingView", conn, if_exists="replace", index=False)

print("CSV data loaded into SQLite table 'BookingView' successfully!")
```

### 2. Verify Data

Check that your data is loaded correctly:

```sql
SELECT COUNT(*) FROM BookingView;
SELECT DISTINCT VendorName FROM BookingView LIMIT 5;
```

## API Endpoints

### Test Endpoint

Use the dedicated test endpoint for SQLite testing:

```bash
POST /api/ask/test
```

**Request:**
```json
{
  "question": "How many bookings do we have?",
  "vendor_id": "4"
}
```

**Response:**
```json
{
  "answer": "You have 25 bookings with a total revenue of ₹45,000.",
  "testing_mode": true,
  "database_type": "SQLite",
  "database_path": "pys_booking.db"
}
```

### Configuration Endpoint

Check the current configuration:

```bash
GET /api/ask/config
```

**Response:**
```json
{
  "testing_mode": true,
  "database_type": "SQLite",
  "sqlite_db_path": "pys_booking.db",
  "ai_available": true,
  "database_connected": true
}
```

## Key Differences

### Database Queries

**MySQL (Production):**
```sql
SELECT COUNT(*) FROM BookingView WHERE vendor_id = :vendor_id;
```

**SQLite (Testing):**
```sql
SELECT COUNT(*) FROM BookingView WHERE vendorName = :vendor_id;
```

### Function Compatibility

The system automatically converts MySQL functions to SQLite equivalents:

| MySQL | SQLite |
|-------|--------|
| `NOW()` | `datetime('now')` |
| `CURDATE()` | `date('now')` |
| `YEAR(date)` | `strftime("%Y", date)` |
| `MONTH(date)` | `strftime("%m", date)` |
| `CONCAT(a, b)` | `a || b` |

## Testing Workflow

### 1. Enable Testing Mode

```bash
export TESTING_MODE=true
export SQLITE_DB_PATH=pys_booking.db
```

### 2. Start the API

```bash
python -m src.analytics_api.main
```

### 3. Test with Sample Questions

```bash
# Test basic functionality
curl -X POST http://localhost:5000/api/ask/test \
  -H "Content-Type: application/json" \
  -d '{"question": "How many bookings do we have?", "vendor_id": "4"}'

# Test revenue queries
curl -X POST http://localhost:5000/api/ask/test \
  -H "Content-Type: application/json" \
  -d '{"question": "What is our total revenue?", "vendor_id": "4"}'

# Test customer queries
curl -X POST http://localhost:5000/api/ask/test \
  -H "Content-Type: application/json" \
  -d '{"question": "How many unique customers do we have?", "vendor_id": "4"}'
```

### 4. Run Test Suite

```bash
python test_sqlite_ask.py
```

## Example Questions for Testing

### Revenue Analysis
- "What's our total revenue this month?"
- "What's the average booking value?"
- "How much did we earn from swimming activities?"

### Booking Analysis
- "How many bookings do we have today?"
- "What's our booking count for weekends?"
- "How many bookings are pending payment?"

### Customer Analysis
- "How many unique customers do we have?"
- "Who are our top customers by booking count?"
- "How many repeat customers do we have?"

### Activity Analysis
- "What's the most popular activity?"
- "How many swimming bookings do we have?"
- "What activities are available?"

## Troubleshooting

### Common Issues

1. **"Testing mode not enabled"**
   - Set `TESTING_MODE=true` environment variable
   - Restart the API server

2. **"Database connection failed"**
   - Check that `pys_booking.db` exists
   - Verify the file path in `SQLITE_DB_PATH`

3. **"No vendor found with ID"**
   - Check that your SQLite database has data
   - Verify the VendorName column has values

4. **"Generated query missing vendor filter"**
   - The LLM might not be generating proper SQLite queries
   - Check the query generation logs

### Debug Steps

1. Check configuration:
   ```bash
   curl http://localhost:5000/api/ask/config
   ```

2. Check health status:
   ```bash
   curl http://localhost:5000/api/ask/health
   ```

3. Check database schema:
   ```bash
   curl http://localhost:5000/api/ask/schema
   ```

4. Run the test suite:
   ```bash
   python test_sqlite_ask.py
   ```

## Production vs Testing

| Feature | Production (MySQL) | Testing (SQLite) |
|---------|-------------------|------------------|
| Database | MySQL | SQLite |
| Vendor Filter | `vendor_id = :vendor_id` | `vendorName = :vendor_id` |
| Date Functions | MySQL functions | SQLite functions |
| Connection Pooling | Yes | No |
| File-based | No | Yes |
| Performance | High | Medium |
| Setup Complexity | High | Low |

## Best Practices

1. **Always test with SQLite first** before deploying to production
2. **Use realistic test data** that matches your production schema
3. **Test edge cases** like empty results and complex queries
4. **Monitor logs** for query generation and execution
5. **Validate responses** to ensure they make business sense

## Migration Notes

When moving from testing to production:

1. Change `TESTING_MODE=false`
2. Update database connection settings
3. Test with production data
4. Monitor query performance
5. Verify vendor ID mapping works correctly

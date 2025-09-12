# Ask API Documentation

## Overview

The Ask API provides a natural language interface to query booking data. Users can ask questions in plain English and receive intelligent responses based on the actual data in the BookingView table.

## Features

- **Natural Language Processing**: Convert user questions to SQL queries using OpenAI GPT-4o-mini
- **Vendor-Scoped Queries**: All queries are automatically scoped to a specific vendor
- **Intelligent Responses**: Convert SQL results back to natural language responses
- **Security**: SQL injection protection and query validation
- **Production Ready**: Comprehensive error handling and logging

## API Endpoints

### POST /api/ask

Ask a natural language question about booking data.

**Request Body:**
```json
{
  "question": "How many bookings do we have this month?",
  "vendor_id": "4"
}
```

**Response:**
```json
{
  "answer": "You have 25 bookings this month with a total revenue of ₹45,000. The bookings are distributed across 8 different activities, with the most popular being 'Swimming' (10 bookings) and 'Gym' (8 bookings)."
}
```

**Error Responses:**
- `400 Bad Request`: Invalid request data
- `500 Internal Server Error`: Processing failed

### GET /api/ask/health

Check the health status of the ask service.

**Response:**
```json
{
  "service": "ask",
  "status": "healthy",
  "components": {
    "llm": "available",
    "database": "available"
  }
}
```

### GET /api/ask/schema

Get the BookingView table schema information.

**Response:**
```json
{
  "table_name": "BookingView",
  "columns": [
    "CustomerName", "BookedForDate", "PersonCount", "BookingStatus",
    "OfferCode", "PaymentMode", "BookingAmount", "VendorName",
    "SlotStartTime", "SlotEndTime", "SubActivity", "SlotAmount",
    "Layout", "Activity", "Type", "BookingTimeStamp", "blockComments",
    "WeekNos", "Status"
  ]
}
```

## Architecture

### Components

1. **AskService**: Main orchestrator service
2. **AskLLMService**: Handles LLM interactions for SQL generation and response formatting
3. **AskDatabaseService**: Manages database connections and query execution
4. **Pydantic Models**: Request/response validation

### Flow

1. **Question Input**: User submits a natural language question with vendor_id
2. **SQL Generation**: LLM converts the question to a parameterized SQL query
3. **Query Validation**: Security checks ensure the query is safe
4. **Database Execution**: Query is executed against the MySQL database
5. **Response Generation**: LLM converts results to natural language
6. **Response Return**: Natural language answer is returned to the user

### Security Features

- **SQL Injection Protection**: All queries use parameterized statements
- **Vendor Scoping**: Every query includes `WHERE vendor_id = :vendor_id`
- **Query Validation**: Dangerous SQL keywords are blocked
- **Error Sanitization**: Raw SQL errors are not exposed to clients

## Database Schema

The API works with the `BookingView` table which contains the following columns:

| Column | Type | Description |
|--------|------|-------------|
| CustomerName | VARCHAR | Name of the customer |
| BookedForDate | DATE | Date the booking is for |
| PersonCount | INT | Number of people in the booking |
| BookingStatus | VARCHAR | Status of the booking |
| OfferCode | VARCHAR | Promotional offer code used |
| PaymentMode | VARCHAR | Payment method used |
| BookingAmount | DECIMAL | Amount paid for the booking |
| VendorName | VARCHAR | Name of the vendor |
| SlotStartTime | TIME | Start time of the booking slot |
| SlotEndTime | TIME | End time of the booking slot |
| SubActivity | VARCHAR | Specific sub-activity |
| SlotAmount | DECIMAL | Amount for the specific slot |
| Layout | VARCHAR | Layout information |
| Activity | VARCHAR | Main activity type |
| Type | VARCHAR | Booking type |
| BookingTimeStamp | DATETIME | When the booking was made |
| blockComments | TEXT | Block comments |
| WeekNos | VARCHAR | Week numbers |
| Status | VARCHAR | Current status |

## Example Questions

Here are some example questions you can ask:

### Revenue Questions
- "What's our total revenue this month?"
- "How much did we earn from swimming activities last week?"
- "What's the average booking value for this vendor?"

### Booking Count Questions
- "How many bookings do we have today?"
- "How many customers booked swimming this month?"
- "What's our booking count for weekends?"

### Customer Analysis
- "Who are our top customers by booking count?"
- "How many repeat customers do we have?"
- "What's the most popular activity?"

### Time-based Analysis
- "What are our peak booking hours?"
- "How many bookings do we have on weekends vs weekdays?"
- "What's our booking trend over the last 30 days?"

### Status Analysis
- "How many cancelled bookings do we have?"
- "What's our cancellation rate?"
- "How many bookings are pending payment?"

## Configuration

The API requires the following environment variables:

- `OPENAI_API_KEY`: OpenAI API key for LLM functionality
- `DATABASE_URL`: MySQL database connection string
- `DATABASE_HOST`: Database host
- `DATABASE_USER`: Database username
- `DATABASE_PASSWORD`: Database password
- `DATABASE_NAME`: Database name
- `DATABASE_PORT`: Database port (default: 3306)

## Error Handling

The API includes comprehensive error handling:

- **Validation Errors**: Invalid request data returns 400 with details
- **AI Service Errors**: LLM failures return 500 with generic message
- **Database Errors**: Query failures return 500 with generic message
- **Security Violations**: Blocked queries return 500 with generic message

All error responses follow this format:
```json
{
  "error": "Error message",
  "details": "Additional details (if available)"
}
```

## Rate Limiting

The ask endpoint is rate-limited to prevent abuse. The rate limit is configured per user and endpoint type.

## Logging

All operations are logged with appropriate levels:
- **INFO**: Normal operations and successful queries
- **WARNING**: Security violations and validation failures
- **ERROR**: Service failures and unexpected errors

## Testing

Run the test suite to verify the implementation:

```bash
python test_ask_api.py
```

The test suite covers:
- Model validation
- Service initialization
- LLM functionality
- Database connectivity
- API endpoint structure

## Production Considerations

1. **Monitoring**: Monitor the health endpoints for service status
2. **Logging**: Set up log aggregation for debugging
3. **Rate Limiting**: Configure appropriate rate limits
4. **Security**: Regularly audit generated SQL queries
5. **Performance**: Monitor query execution times
6. **Backup**: Ensure database backups are in place

## Troubleshooting

### Common Issues

1. **"OpenAI API key not configured"**: Set the OPENAI_API_KEY environment variable
2. **"Database connection failed"**: Check database credentials and connectivity
3. **"Generated query failed security validation"**: The LLM generated a potentially dangerous query
4. **"Information not currently available"**: The query returned no results

### Debug Steps

1. Check the health endpoint: `GET /api/ask/health`
2. Verify database connectivity
3. Check OpenAI API key configuration
4. Review logs for specific error messages
5. Test with simple questions first

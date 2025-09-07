# API Configuration Guide

## Environment Variables

Create a `.env.local` file in the `react-app` directory with the following variables:

```bash
# API Configuration
REACT_APP_API_URL=http://127.0.0.1:5000/api

# Authentication Configuration
REACT_APP_ENABLE_AUTH=true
REACT_APP_AUTH_TOKEN=your-actual-jwt-token-here

# App Configuration
REACT_APP_VERSION=1.0.0
```

## Configuration Options

### REACT_APP_API_URL
- **Description**: Base URL for the Python backend API
- **Default**: `http://127.0.0.1:5000/api`
- **Example**: `http://localhost:5000/api` or `https://your-api-domain.com/api`

### REACT_APP_ENABLE_AUTH
- **Description**: Enable/disable JWT authentication
- **Values**: `true` or `false`
- **Default**: `false`

### REACT_APP_AUTH_TOKEN
- **Description**: JWT token for API authentication
- **Required**: Only when `REACT_APP_ENABLE_AUTH=true`
- **Example**: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

## Setup Instructions

1. **Copy the example file:**
   ```bash
   cp .env.example .env.local
   ```

2. **Update the JWT token:**
   - Replace `your-actual-jwt-token-here` with your actual JWT token
   - Get the token from your Python backend authentication endpoint

3. **Start the React app:**
   ```bash
   npm start
   ```

## Testing Without Authentication

If you want to test without authentication:

```bash
# In .env.local
REACT_APP_ENABLE_AUTH=false
# REACT_APP_AUTH_TOKEN=  # Leave empty or comment out
```

## Backend Requirements

Your Python backend should:

1. **Accept JWT tokens** in the X-Auth-Token header:
   ```
   X-Auth-Token: <your-jwt-token>
   ```

2. **Handle file uploads** at the `/upload` endpoint:
   - Accept `multipart/form-data`
   - Return JSON response with success status and data

3. **Provide CORS support** for the React frontend

## Troubleshooting

### JWT Token Not Provided Error
- Check that `REACT_APP_ENABLE_AUTH=true`
- Verify `REACT_APP_AUTH_TOKEN` is set correctly
- Ensure the token is valid and not expired

### CORS Errors
- Make sure your Python backend has CORS enabled
- Check that the API URL matches your backend

### Connection Refused
- Verify your Python backend is running
- Check the `REACT_APP_API_URL` is correct
- Ensure the port is not blocked by firewall

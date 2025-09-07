// API Configuration
export interface ApiConfig {
  baseURL: string;
  adminBaseURL: string;
  timeout: number;
  retryAttempts: number;
  authToken?: string;
  enableAuth: boolean;
}

// Default configuration
const defaultConfig: ApiConfig = {
  baseURL:  'http://127.0.0.1:5000/api',
  adminBaseURL: 'http://3.108.184.168:8080',
  timeout: 60000,
  retryAttempts: 3,
  authToken: 'eyJhbGciOiJIUzI1NiJ9.eyJqdGkiOiI2YTljYWFjYS0wNWM2LTQ0ZjItOTQ1YS00ZmVmNDJkODZjODEiLCJpYXQiOjE3NTcwMTE4OTgsInN1YiI6IjYzODI1MTcxODEiLCJpc3MiOiJhbmFuZHBsYXlzIiwiUk9MRV9QUk9WSURFUiI6IkF2YWlsYWJsZSIsIlJPTEVfVkVORE9SIjoiQXZhaWxhYmxlIiwiZXhwIjoxNzU4NDgzMTI3fQ.PltryJBYg0_DGLo98gEdC-ku3Bi3YNUwVOpxJPNEOIY',
  enableAuth:  true,
};

// Load configuration from environment variables
export const apiConfig: ApiConfig = {
  ...defaultConfig,
  // Override with environment variables if available
  baseURL: process.env.REACT_APP_API_URL || defaultConfig.baseURL,
  adminBaseURL: process.env.REACT_APP_ADMIN_BASE_URL || defaultConfig.adminBaseURL,
  authToken: process.env.REACT_APP_AUTH_TOKEN || defaultConfig.authToken,
  enableAuth: process.env.REACT_APP_ENABLE_AUTH === 'true' || defaultConfig.enableAuth,
};

// Helper function to get auth token
export const getAuthToken = (): string | undefined => {
  return apiConfig.enableAuth ? apiConfig.authToken : undefined;
};

// Helper function to check if auth is enabled
export const isAuthEnabled = (): boolean => {
  return apiConfig.enableAuth && !!apiConfig.authToken;
};

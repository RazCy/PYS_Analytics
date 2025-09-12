import axios, { AxiosInstance, AxiosResponse, AxiosError } from 'axios';
import { ApiResponse, ApiClientConfig } from '@/types';
import { apiConfig, getAuthToken, isAuthEnabled } from '@/config/api.config';

class ApiService {
  private client: AxiosInstance;
  private config: ApiClientConfig;

  constructor(config: ApiClientConfig) {
    this.config = config;
    this.client = axios.create({
      baseURL: config.baseURL,
      timeout: config.timeout,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Set auth token if available
    if (isAuthEnabled()) {
      const token = this.getAuthToken();
      if (token) {
        this.setAuthToken(token);
        console.log('🔐 DEBUG: API Service initialized with token:', token);
      } else {
        console.log('⚠️ DEBUG: Auth enabled but no token found');
      }
    } else {
      console.log('ℹ️ DEBUG: Authentication disabled');
    }

    this.setupInterceptors();
  }

  /**
   * Get authentication token from cookie or config
   * Priority: Cookie "token" > Config token
   */
  private getAuthToken(): string | null {
    // First try to get token from cookie
    const cookieToken = this.getCookieValue('token');
    if (cookieToken) {
      console.log('🍪 DEBUG: Token found in cookie:', cookieToken.substring(0, 20) + '...');
      return cookieToken;
    }

    // Fallback to config token for testing
    if (this.config.authToken) {
      console.log('⚙️ DEBUG: Using config token for testing:', this.config.authToken.substring(0, 20) + '...');
      return this.config.authToken;
    }

    console.log('❌ DEBUG: No token found in cookie or config');
    return null;
  }

  /**
   * Get cookie value by name
   */
  private getCookieValue(name: string): string | null {
    if (typeof document === 'undefined') {
      // Server-side rendering or no document available
      return null;
    }

    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) {
      const cookieValue = parts.pop()?.split(';').shift();
      return cookieValue || null;
    }
    return null;
  }

  /**
   * Set token in cookie for testing purposes
   * @param token - The token to set
   * @param days - Number of days until cookie expires (default: 7)
   */
  public setTokenCookie(token: string, days: number = 7): void {
    if (typeof document === 'undefined') {
      console.warn('⚠️ Cannot set cookie: document not available (SSR)');
      return;
    }

    const expires = new Date();
    expires.setTime(expires.getTime() + (days * 24 * 60 * 60 * 1000));
    
    document.cookie = `token=${token}; expires=${expires.toUTCString()}; path=/; SameSite=Strict`;
    console.log('🍪 DEBUG: Token set in cookie:', token.substring(0, 20) + '...');
  }

  /**
   * Clear token cookie
   */
  public clearTokenCookie(): void {
    if (typeof document === 'undefined') {
      console.warn('⚠️ Cannot clear cookie: document not available (SSR)');
      return;
    }

    document.cookie = 'token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
    console.log('🍪 DEBUG: Token cookie cleared');
  }

  private setupInterceptors() {
    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Get fresh token on each request (in case cookie was updated)
        const token = this.getAuthToken();
        if (token) {
          config.headers['X-Auth-Token'] = token;
          console.log('🔐 DEBUG: Token being sent in X-Auth-Token header:', token.substring(0, 20) + '...');
        } else {
          console.log('⚠️ DEBUG: No auth token available');
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        return response;
      },
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          console.error('🔐 Authentication failed:', error.response.data);
          
          // Only handle unauthorized if we have an auth token
          if (this.config.authToken) {
            console.warn('Token provided but authentication failed - token may be invalid or expired');
            this.handleUnauthorized();
          } else {
            console.warn('No auth token provided - authentication required');
          }
        }
        return Promise.reject(error);
      }
    );
  }

  private handleUnauthorized() {
    // Clear auth token and redirect to login
    localStorage.removeItem('authToken');
    window.location.href = '/login';
  }

  public setAuthToken(token: string) {
    this.config.authToken = token;
    this.client.defaults.headers['X-Auth-Token'] = token;
  }

  public clearAuthToken() {
    this.config.authToken = undefined;
    delete this.client.defaults.headers['X-Auth-Token'];
  }

  // Initialize with mock token for testing
  public initializeWithMockAuth() {
    const mockToken = 'mock-jwt-token-for-testing';
    this.setAuthToken(mockToken);
    console.log('API initialized with mock authentication token');
  }

  // Check if we have authentication
  public hasAuth(): boolean {
    return !!this.config.authToken;
  }

  // Get authentication status info
  public getAuthStatus(): { hasToken: boolean; tokenPreview: string; isEnabled: boolean } {
    return {
      hasToken: !!this.config.authToken,
      tokenPreview: this.config.authToken ? `${this.config.authToken.substring(0, 10)}...` : 'None',
      isEnabled: isAuthEnabled()
    };
  }


  // Generic request methods
  private async request<T>(method: string, url: string, data?: any): Promise<ApiResponse<T>> {
    try {
      const response = await this.client.request({
        method,
        url,
        data,
      });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  private handleError(error: any): Error {
    if (error.response) {
      const status = error.response.status;
      const data = error.response.data;
      
      // Handle specific HTTP status codes
      switch (status) {
        case 401:
          return new Error('JWT token not provided or invalid. Please check your authentication configuration.');
        case 403:
          return new Error('Access forbidden. Your token may have expired or lack required permissions.');
        case 404:
          return new Error('API endpoint not found. Please check the API URL configuration.');
        case 500:
          return new Error('Internal server error. Please try again later.');
        default:
          return new Error(data?.message || `HTTP ${status}: An error occurred`);
      }
    } else if (error.request) {
      return new Error('Network error - please check your connection and ensure the backend API is running');
    } else {
      return new Error('An unexpected error occurred');
    }
  }

  // Health check
  public async healthCheck(): Promise<boolean> {
    try {
      const response = await this.client.get('/health');
      return response.status === 200;
    } catch {
      return false;
    }
  }

  // Check if backend is available
  public async isBackendAvailable(): Promise<boolean> {
    try {
      const response = await this.client.get('/');
      return response.status === 200;
    } catch (error) {
      console.warn('Backend not available:', error);
      return false;
    }
  }

  // Test API connection with auth
  public async testConnection(): Promise<{ success: boolean; message: string; headers: any; tokenStatus: string }> {
    try {
      console.log('🧪 Testing API connection...');
      console.log('📋 Request headers:', this.client.defaults.headers);
      console.log('🔑 Auth token configured:', !!this.config.authToken);
      console.log('🔑 Token value:', this.config.authToken ? `${this.config.authToken.substring(0, 10)}...` : 'None');
      
      const response = await this.client.get('/health');
      return {
        success: true,
        message: 'Connection successful',
        headers: response.headers,
        tokenStatus: this.config.authToken ? 'Token provided' : 'No token'
      };
    } catch (error: any) {
      console.error('❌ Connection test failed:', error);
      return {
        success: false,
        message: error.message || 'Connection failed',
        headers: error.response?.headers || {},
        tokenStatus: this.config.authToken ? 'Token provided but failed' : 'No token provided'
      };
    }
  }

  // Dashboard endpoints
  public async getDashboardData(): Promise<ApiResponse> {
    console.log('🔐 DEBUG: Dashboard request - Auth token available:', !!this.config.authToken);
    console.log('🔐 DEBUG: Dashboard request - Token:', this.config.authToken);
    
    try {
      const response = await this.client.get('/dashboard-data');
      
      console.log('📊 DEBUG: Dashboard response:', response);
      return response.data;
    } catch (error) {
      console.error('📊 DEBUG: Dashboard error:', error);
      throw this.handleError(error);
    }
  }

  public async loadDatabaseData(): Promise<ApiResponse> {
    console.log('🔐 DEBUG: Dashboard request - Auth token available:', !!this.config.authToken);
    console.log('🔐 DEBUG: Dashboard request - Token:', this.config.authToken);
    
    try {
      const response = await this.client.post('/load-database-data', {
        vendor_id: 4
      }, {
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      console.log('📊 DEBUG: Dashboard response:', response);
      return response.data;
    } catch (error) {
      console.error('📊 DEBUG: Dashboard error:', error);
      throw this.handleError(error);
    }
  }


  public async getRecentBookings(): Promise<ApiResponse> {
    console.log('🔐 DEBUG: Recent bookings request - Auth token available:', !!this.config.authToken);
    return this.request('GET', '/recent-bookings');
  }

  public async getVendors(): Promise<ApiResponse> {
    console.log('🔐 DEBUG: Vendors request - Auth token available:', !!this.config.authToken);
    return this.request('GET', '/vendors');
  }

  public async getCurrentUser(): Promise<ApiResponse> {
    console.log('🔐 DEBUG: GetCurrentUser request - Auth token available:', !!this.config.authToken);
    
    const url = `${this.config.adminBaseURL}/api/service/rest/user/getCurrentUser`;
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };

    if (this.config.authToken) {
      headers['X-Auth-Token'] = this.config.authToken;
    }

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers,
        signal: AbortSignal.timeout(this.config.timeout),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return {
        success: true,
        data: data,
        message: 'Success',
      };
    } catch (error) {
      console.error('❌ GetCurrentUser API error:', error);
      throw error;
    }
  }

  // Upload endpoints
  public async uploadCsv(file: File): Promise<ApiResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    console.log('📁 DEBUG: Upload request - File:', file.name, 'Size:', file.size);
    
    try {
      // Use the main client with interceptors (token will be added automatically)
      const response = await this.client.post('/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      console.log('✅ DEBUG: Upload response received:', response);
      return response.data;
    } catch (error) {
      console.error('❌ DEBUG: Upload error:', error);
      throw this.handleError(error);
    }
  }

  // Patterns endpoints
  public async getPatternsData(): Promise<ApiResponse> {
    return this.request('GET', '/customer-patterns');
  }

  // Analysis endpoints
  public async getAnalysisData(): Promise<ApiResponse> {
    return this.request('GET', '/analysis');
  }

  public async getRFMAnalysis(): Promise<ApiResponse> {
    return this.request('GET', '/rfm-analysis');
  }

  // Recommendations endpoints
  public async getRecommendations(): Promise<ApiResponse> {
    return this.request('GET', '/customer-recommendations');
  }

  public async getEnhancedRecommendations(): Promise<ApiResponse> {
    return this.request('GET', '/recommendations');
  }

  // Customer endpoints
  public async getCustomerData(): Promise<ApiResponse> {
    return this.request('GET', '/customers');
  }

  // Predictions endpoints
  public async getPredictions(predictionType: string = "cancellation", days: number = 30): Promise<ApiResponse> {
    try {
      const response = await this.client.post('/predictions', {
        type: predictionType,
        days: days
      }, {
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }

  // Chatbot endpoints
  public async sendChatMessage(question: string, vendorId: string = "4"): Promise<ApiResponse> {
    console.log('🤖 DEBUG: Chatbot request - Question:', question, 'Vendor ID:', vendorId);
    
    try {
      const response = await this.client.post('/ask/test', {
        question: question,
        vendor_id: vendorId
      }, {
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      console.log('🤖 DEBUG: Chatbot response:', response);
      return response.data;
    } catch (error) {
      console.error('🤖 DEBUG: Chatbot error:', error);
      throw this.handleError(error);
    }
  }

  // Export endpoints
  public async exportData(format: 'csv' | 'xlsx' | 'pdf', data: any): Promise<Blob> {
    try {
      const response = await this.client.post('/export', {
        format,
        data,
      }, {
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      throw this.handleError(error);
    }
  }
}

// Create default instance using the config
const apiClientConfig: ApiClientConfig = {
  baseURL: apiConfig.baseURL,
  adminBaseURL: apiConfig.adminBaseURL,
  timeout: apiConfig.timeout,
  retryAttempts: apiConfig.retryAttempts,
  authToken: apiConfig.authToken,
};

export const apiService = new ApiService(apiClientConfig);
export default apiService;

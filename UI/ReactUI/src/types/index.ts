// API Response Types
export interface ApiResponse<T = any> {
  success: boolean;
  data: T;
  message?: string;
  answer?: string;
  error?: string;
}

// Dashboard Types
export interface DashboardMetrics {
  totalBookings: number;
  totalRevenue: number;
  averageBookingValue: number;
  conversionRate: number;
  monthlyGrowth: number;
  weeklyGrowth: number;
  dailyGrowth: number;
}

// Dashboard API Response Types
export interface DashboardData {
  avg_booking_value: number;
  avg_lead_days: number;
  cancellation_rate: number;
  repeat_customer_rate: number;
  total_bookings: number;
  total_customers: number;
  total_revenue: number;
}

export interface ChartData {
  name: string;
  value: number;
  color?: string;
}

export interface TimeSeriesData {
  date: string;
  value: number;
  label?: string;
}

// Upload Types
export interface UploadResponse {
  success: boolean;
  rows_processed: number;
  message: string;
  errors: any;
  data?: any[];
}

export interface FileUpload {
  file: File;
  preview: string;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
}

// Customer Analysis Types
export interface CustomerSegment {
  id: string;
  name: string;
  description: string;
  count: number;
  revenue: number;
  avgOrderValue: number;
  frequency: number;
  recency: number;
}

export interface RFMAnalysis {
  customerId: string;
  customerName: string;
  recency: number;
  frequency: number;
  monetary: number;
  rfmScore: string;
  segment: string;
}

// Recommendation Types
export interface Recommendation {
  id: string;
  type: 'upsell' | 'cross-sell' | 'retention' | 'acquisition';
  title: string;
  description: string;
  priority: 'high' | 'medium' | 'low';
  impact: number;
  effort: number;
  status: 'pending' | 'in-progress' | 'completed' | 'dismissed';
  targetCustomers: string[];
  expectedRevenue: number;
}

// Pattern Analysis Types
export interface BookingPattern {
  id: string;
  pattern: string;
  frequency: number;
  confidence: number;
  description: string;
  examples: string[];
}

// API Client Types
export interface ApiClientConfig {
  baseURL: string;
  adminBaseURL: string;
  timeout: number;
  retryAttempts: number;
  authToken?: string;
}

// Component Props Types
export interface PageProps {
  className?: string;
}

export interface ChartProps {
  data: ChartData[] | TimeSeriesData[];
  width?: number;
  height?: number;
  title?: string;
  subtitle?: string;
}

// Form Types
export interface DateRange {
  startDate: Date;
  endDate: Date;
}

export interface FilterOptions {
  dateRange: DateRange;
  serviceType?: string;
  status?: string;
  customerSegment?: string;
}

// Error Types
export interface AppError {
  code: string;
  message: string;
  details?: any;
  timestamp: number;
}

// Booking Types
export interface Booking {
  id: string;
  customerName: string;
  service: string;
  amount: number;
  date: string;
  status: string;
}

// User and Role Types
export interface User {
  id: string;
  name: string;
  email?: string;
  roles: string[];
  vendorId?: string;
  vendorName?: string;
}

export type UserRole = 'ROLE_ADMIN' | 'ROLE_VENDOR' | 'ROLE_PROVIDER';

// Navigation Types
export interface NavigationItem {
  id: string;
  label: string;
  icon: string;
  path: string;
  badge?: number;
  children?: NavigationItem[];
  requiredRoles?: UserRole[];
}

// Notification Types
export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message: string;
  timestamp: number;
  read: boolean;
  actions?: Array<{
    label: string;
    action: () => void;
  }>;
}

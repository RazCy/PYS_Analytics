import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface DashboardData {
  totalBookings: number;
  totalRevenue: number;
  averageBookingValue: number;
  conversionRate: number;
  monthlyGrowth: number;
  topServices: Array<{
    name: string;
    count: number;
    revenue: number;
  }>;
  recentBookings: Array<{
    id: string;
    customerName: string;
    service: string;
    amount: number;
    date: string;
    status: string;
  }>;
}

interface DataState {
  dashboardData: DashboardData | null;
  uploadData: any[] | null;
  patternsData: any[] | null;
  analysisData: any[] | null;
  recommendationsData: any[] | null;
  loading: boolean;
  error: string | null;
  lastUpdated: number | null;
}

const initialState: DataState = {
  dashboardData: null,
  uploadData: null,
  patternsData: null,
  analysisData: null,
  recommendationsData: null,
  loading: false,
  error: null,
  lastUpdated: null,
};

export const dataSlice = createSlice({
  name: 'data',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setDashboardData: (state, action: PayloadAction<DashboardData>) => {
      state.dashboardData = action.payload;
      state.lastUpdated = Date.now();
    },
    setUploadData: (state, action: PayloadAction<any[]>) => {
      state.uploadData = action.payload;
      state.lastUpdated = Date.now();
    },
    setPatternsData: (state, action: PayloadAction<any[]>) => {
      state.patternsData = action.payload;
      state.lastUpdated = Date.now();
    },
    setAnalysisData: (state, action: PayloadAction<any[]>) => {
      state.analysisData = action.payload;
      state.lastUpdated = Date.now();
    },
    setRecommendationsData: (state, action: PayloadAction<any[]>) => {
      state.recommendationsData = action.payload;
      state.lastUpdated = Date.now();
    },
    clearData: (state) => {
      state.dashboardData = null;
      state.uploadData = null;
      state.patternsData = null;
      state.analysisData = null;
      state.recommendationsData = null;
      state.error = null;
      state.lastUpdated = null;
    },
  },
});

export const {
  setLoading,
  setError,
  setDashboardData,
  setUploadData,
  setPatternsData,
  setAnalysisData,
  setRecommendationsData,
  clearData,
} = dataSlice.actions;

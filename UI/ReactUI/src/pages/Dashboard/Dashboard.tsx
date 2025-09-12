import React, { useEffect } from 'react';
import {
  Box,
  Typography,
  Grid,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import { useQuery } from 'react-query';
import { useDispatch, useSelector } from 'react-redux';
import { apiService } from '@/services/api';
import { setLoading, addNotification, toggleChatbot } from '@/store/slices/uiSlice';
import { setDashboardData } from '@/store/slices/dataSlice';
import { KPICard } from '@/components/Dashboard/KPICard';
import { ChartCard } from '@/components/Dashboard/ChartCard';
import { PeakAnalysisCard } from '@/components/Dashboard/PeakAnalysisCard';
import { RecentActivity } from '@/components/Dashboard/RecentActivity';
import { BusinessInsights } from '@/components/Dashboard/BusinessInsights';
import { Chatbot } from '@/components/Chatbot/Chatbot';
import { Booking } from '@/types';
import { RootState } from '@/store/store';

export const Dashboard: React.FC = () => {
  const dispatch = useDispatch();
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const chatbotOpen = useSelector((state: RootState) => state.ui.chatbotOpen);

  // First load database data, then fetch dashboard data
  const { data: databaseData, isLoading: isDatabaseLoading, error: databaseError } = useQuery(
    'load-database',
    () => apiService.loadDatabaseData(),
    {
      onSuccess: (data) => {
        console.log('🗄️ Database loaded successfully:', data);
      },
      onError: (error) => {
        console.error('❌ Database load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load database',
        }));
      },
    }
  );

  // Fetch dashboard data from API (only after database is loaded)
  const { data, isLoading, error } = useQuery(
    'dashboard',
    () => apiService.getDashboardData(),
    {
      enabled: !!databaseData, // Only run after database is loaded
      onSuccess: (data) => {
        console.log('📊 Dashboard data loaded from API:', data);
        dispatch(setDashboardData(data.data));
      },
      onError: (error) => {
        console.error('❌ Dashboard data load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load dashboard data',
        }));
      },
    }
  );

  // Fetch recent bookings from API
  const { data: recentBookingsData, isLoading: isRecentBookingsLoading } = useQuery(
    'recent-bookings',
    () => apiService.getRecentBookings(),
    {
      onSuccess: (data) => {
        console.log('📋 Recent bookings loaded from API:', data);
      },
      onError: (error) => {
        console.error('❌ Recent bookings load failed:', error);
      },
    }
  );


  useEffect(() => {
    dispatch(setLoading(isDatabaseLoading || isLoading || isRecentBookingsLoading));
  }, [isDatabaseLoading, isLoading, isRecentBookingsLoading, dispatch]);


  // Use API data or fallback to default values
  const rawData = data?.data || data;
  console.log('🔍 Raw API Response:', rawData);
  
  // Map API response to dashboard data structure
  const dashboardData = rawData && typeof rawData === 'object' && 'total_bookings' in rawData ? {
    totalBookings: rawData.total_bookings || 0,
    totalRevenue: rawData.total_revenue || 0,
    averageBookingValue: rawData.avg_booking_value || 0,
    conversionRate: rawData.repeat_customer_rate || 0,
    monthlyGrowth: rawData.monthly_growth || rawData.growth_rate || 0,
    // New growth fields from API
    total_bookings_growth: rawData.total_bookings_growth || 0,
    total_revenue_growth: rawData.total_revenue_growth || 0,
    avg_booking_value_growth: rawData.avg_booking_value_growth || 0,
    conversion_rate_growth: rawData.conversion_rate_growth || 0,
    topServices: rawData.patterns?.activity_popularity ? Object.entries(rawData.patterns.activity_popularity).map(([name, count]) => ({
      name: name,
      value: count as number
    })) : [],
    recentBookings: [],
    revenueTrend: rawData.patterns?.monthly_bookings ? Object.entries(rawData.patterns.monthly_bookings).map(([month, value]) => ({
      name: new Date(2025, parseInt(month) - 1).toLocaleDateString('en-US', { month: 'short' }),
      value: value as number
    })) : [],
    hourlyData: rawData.patterns?.hourly_bookings ? Object.entries(rawData.patterns.hourly_bookings).map(([hour, count]) => ({
      hour: `${hour.padStart(2, '0')}:00`,
      bookings: count as number
    })) : [],
    weeklyDistribution: rawData.weekly_distribution || rawData.booking_distribution || [],
    cancellationRate: rawData.cancellation_rate || 0,
    totalCustomers: rawData.total_customers || 0,
    avgLeadDays: rawData.avg_lead_days || 0,
  } : {
    // Minimal fallback when no API data
    totalBookings: 0,
    totalRevenue: 0,
    averageBookingValue: 0,
    conversionRate: 0,
    monthlyGrowth: 0,
    total_bookings_growth: 0,
    total_revenue_growth: 0,
    avg_booking_value_growth: 0,
    conversion_rate_growth: 0,
    topServices: [],
    recentBookings: [],
    revenueTrend: [],
    hourlyData: [],
    weeklyDistribution: [],
    cancellationRate: 0,
    totalCustomers: 0,
    avgLeadDays: 0,
  };

  // Use hourly data from API or fallback to empty array
  const hourlyData = dashboardData.hourlyData.length > 0 ? dashboardData.hourlyData : [];

  // Map recent bookings data from API
  const recentBookingsRaw = recentBookingsData?.data || recentBookingsData;
  const recentBookings = recentBookingsRaw?.recent_bookings ? 
    recentBookingsRaw.recent_bookings.map((booking: any) => ({
      id: booking.booking_timestamp || Date.now().toString(),
      customerName: booking.customer_name,
      service: booking.activity,
      amount: booking.booking_amount,
      date: booking.booked_for_date,
      status: booking.booking_status?.toLowerCase() || 'pending',
      personCount: booking.person_count,
      paymentMode: booking.payment_mode,
      leadTimeDays: booking.lead_time_days,
      isCancelled: booking.is_cancelled
    })) : [];

  // Debug logging
  console.log('📊 Dashboard Debug Info:');
  console.log('   API Response:', data);
  console.log('   Raw Data:', rawData);
  console.log('   Dashboard Data:', dashboardData);
  console.log('   Recent Bookings API Response:', recentBookingsData);
  console.log('   Recent Bookings Raw Data:', recentBookingsRaw);
  console.log('   Recent Bookings Array:', recentBookingsRaw?.recent_bookings);
  console.log('   Mapped Recent Bookings:', recentBookings);
  console.log('   Is Loading:', isLoading);
  console.log('   Error:', error instanceof Error ? error.message : error);
  
  // Additional debugging for API issues
  if (databaseError) {
    console.error('🚨 Database Error Details:', {
      message: databaseError instanceof Error ? databaseError.message : databaseError,
      status: databaseError instanceof Error ? 'Unknown' : 'Unknown',
      data: databaseError instanceof Error ? null : databaseError,
    });
  }
  
  if (error) {
    console.error('🚨 Dashboard API Error Details:', {
      message: error instanceof Error ? error.message : error,
      status: error instanceof Error ? 'Unknown' : 'Unknown',
      data: error instanceof Error ? null : error,
    });
  }

  // Show loading state
  if (isDatabaseLoading || isLoading) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="h6" color="text.secondary">
          {isDatabaseLoading ? 'Loading database...' : 'Loading dashboard data...'}
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          {isDatabaseLoading ? 'Initializing database connection...' : 'Fetching data from API...'}
        </Typography>
      </Box>
    );
  }

 

  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: { xs: 3, sm: 4 } }}>
        <Typography 
          variant={isMobile ? "h5" : "h4"} 
          component="h1" 
          gutterBottom
          sx={{ 
            fontSize: { xs: '1.5rem', sm: '2rem' },
            lineHeight: 1.2
          }}
        >
          📊 Business Dashboard
        </Typography>
        <Typography 
          variant="body1" 
          color="text.secondary"
          sx={{ 
            fontSize: { xs: '0.875rem', sm: '1rem' },
            display: { xs: 'none', sm: 'block' }
          }}
        >
          Real-time insights into your booking performance
        </Typography>
      </Box>

      {/* KPI Cards */}
      <Grid container spacing={{ xs: 2, sm: 3 }} sx={{ mb: { xs: 3, sm: 4 } }}>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Total Bookings"
            value={dashboardData.totalBookings}
            change={dashboardData.total_bookings_growth}
            format="number"
            icon="📈"
            color="primary"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Total Revenue"
            value={dashboardData.totalRevenue}
            change={dashboardData.total_revenue_growth}
            format="currency"
            icon="💰"
            color="success"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Avg Booking Value"
            value={dashboardData.averageBookingValue}
            change={dashboardData.avg_booking_value_growth}
            format="currency"
            icon="💎"
            color="warning"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Conversion Rate"
            value={dashboardData.conversionRate}
            change={dashboardData.conversion_rate_growth}
            format="percentage"
            icon="🎯"
            color="info"
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={{ xs: 2, sm: 3 }} sx={{ mb: { xs: 3, sm: 4 } }}>
        <Grid item xs={12} md={6}>
          <ChartCard
            title="Revenue Trend"
            subtitle="Monthly revenue over time"
            type="line"
            color="success"
            data={dashboardData.revenueTrend}
          />
        </Grid>
        <Grid item xs={12} md={6}>
          <PeakAnalysisCard
            data={hourlyData}
            title="Peak Hours Analysis"
            subtitle="Booking patterns throughout the day with dynamic coloring"
            xAxisKey="hour"
            color="info"
          />
        </Grid>
      </Grid>

      {/* Second Charts Row */}
      <Grid container spacing={{ xs: 2, sm: 3 }} sx={{ mb: { xs: 3, sm: 4 } }}>
        <Grid item xs={12} md={6}>
          <ChartCard
            title="Top Services"
            subtitle="Most popular services"
            type="pie"
            color="secondary"
            data={dashboardData.topServices}
          />
        </Grid>
        <Grid item xs={12} md={6}>
          <ChartCard
            title="Booking Distribution"
            subtitle="Weekly booking patterns"
            type="bar"
            color="info"
            data={dashboardData.weeklyDistribution}
          />
        </Grid>
      </Grid>

      {/* Bottom Row */}
      <Grid container spacing={{ xs: 2, sm: 3 }}>
        <Grid item xs={12} md={6}>
          <RecentActivity bookings={recentBookings} />
        </Grid>
        <Grid item xs={12} md={6}>
          <BusinessInsights data={dashboardData} />
        </Grid>
      </Grid>

      {/* Chatbot */}
      <Chatbot 
        isOpen={chatbotOpen} 
        onToggle={() => dispatch(toggleChatbot())} 
      />
    </Box>
  );
};

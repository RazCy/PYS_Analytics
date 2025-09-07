import React, { useEffect, useState } from 'react';
import { 
  Box, 
  Typography, 
  Card, 
  CardContent, 
  Grid, 
  CircularProgress, 
  Alert,
  Tabs,
  Tab,
  Paper,
  Chip,
  Button,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemIcon
} from '@mui/material';
import { 
  AccessTime as TimeIcon,
  TrendingUp as TrendingIcon,
  Psychology as BehaviorIcon,
  Schedule as LeadTimeIcon,
  CalendarToday as SeasonalIcon,
  Download as DownloadIcon,
  Lightbulb as InsightIcon,
  Warning as WarningIcon,
  CheckCircle as SuccessIcon
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { useDispatch } from 'react-redux';
import { apiService } from '@/services/api';
import { setLoading, addNotification } from '@/store/slices/uiSlice';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';
import { PeakAnalysisCard } from '@/components/Dashboard/PeakAnalysisCard';
import { ChartCard } from '@/components/Dashboard/ChartCard';

interface PatternsData {
  activity_popularity: { [key: string]: number };
  daily_bookings: { [key: string]: number };
  hourly_bookings: { [key: string]: number };
  lead_time_distribution: { [key: string]: number };
  monthly_bookings: { [key: string]: number };
  seasonal_bookings: { [key: string]: number };
  weekend_vs_weekday: {
    weekday_bookings: number;
    weekend_bookings: number;
  };
}

interface ChartDataItem {
  hour?: string;
  day?: string;
  month?: string;
  season?: string;
  period?: string;
  name?: string;
  bookings: number;
  value?: number;
  count?: number;
}

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`patterns-tabpanel-${index}`}
      aria-labelledby={`patterns-tab-${index}`}
      {...other}
    >
      {value === index && (
        <Box sx={{ p: 3 }}>
          {children}
        </Box>
      )}
    </div>
  );
}

export const BookingPatterns: React.FC = () => {
  const dispatch = useDispatch();
  const [tabValue, setTabValue] = useState(0);

  const { data, isLoading, error } = useQuery(
    'patterns',
    () => apiService.getPatternsData(),
    {
      onSuccess: (data) => {
        console.log('📊 Patterns data loaded from API:', data);
        dispatch(addNotification({
          type: 'success',
          title: 'Success',
          message: 'Patterns data loaded successfully',
        }));
      },
      onError: (error) => {
        console.error('❌ Patterns data load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load patterns data',
        }));
      },
    }
  );

  useEffect(() => {
    dispatch(setLoading(isLoading));
  }, [isLoading, dispatch]);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress />
        <Typography variant="h6" sx={{ ml: 2 }}>
          Loading patterns data...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error">
          Failed to load patterns data. Please check your API connection.
        </Alert>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Error: {error instanceof Error ? error.message : 'Unknown error occurred'}
        </Typography>
      </Box>
    );
  }

  // Handle API response - extract data from ApiResponse structure
  const rawData = data?.data || data;
  const patternsData: PatternsData = (rawData && typeof rawData === 'object' && 'activity_popularity' in rawData) 
    ? rawData as PatternsData
    : {
        activity_popularity: {},
        daily_bookings: {},
        hourly_bookings: {},
        lead_time_distribution: {},
        monthly_bookings: {},
        seasonal_bookings: {},
        weekend_vs_weekday: { weekday_bookings: 0, weekend_bookings: 0 }
      };

  // Calculate key metrics
  const totalBookings = Object.values(patternsData.hourly_bookings || {}).reduce((sum: number, val: any) => sum + val, 0);
  const peakHour = Object.keys(patternsData.hourly_bookings || {}).reduce((a, b) => 
    (patternsData.hourly_bookings || {})[a] > (patternsData.hourly_bookings || {})[b] ? a : b, '0');
  const weekendRatio = patternsData.weekend_vs_weekday ? 
    Math.round((patternsData.weekend_vs_weekday.weekend_bookings || 0) / 
    ((patternsData.weekend_vs_weekday.weekday_bookings || 0) + (patternsData.weekend_vs_weekday.weekend_bookings || 0)) * 100) : 0;
  const mostPopular = Object.keys(patternsData.activity_popularity || {}).reduce((a, b) => 
    (patternsData.activity_popularity || {})[a] > (patternsData.activity_popularity || {})[b] ? a : b, '');

  // Prepare chart data
  const hourlyData: ChartDataItem[] = Object.entries(patternsData.hourly_bookings || {}).map(([hour, count]) => ({
    hour: `${hour.padStart(2, '0')}:00`,
    bookings: count as number
  }));

  const dailyData: ChartDataItem[] = Object.entries(patternsData.daily_bookings || {}).map(([day, count]) => {
    const dayNames = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    return {
      day: dayNames[parseInt(day)] || `Day ${day}`,
      bookings: count as number
    };
  });

  const serviceData: ChartDataItem[] = Object.entries(patternsData.activity_popularity || {}).map(([service, count]) => ({
    name: service,
    value: count as number,
    bookings: count as number
  }));

  const monthlyData: ChartDataItem[] = Object.entries(patternsData.monthly_bookings || {}).map(([month, count]) => {
    const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return {
      month: monthNames[parseInt(month) - 1] || `Month ${month}`,
      bookings: count as number
    };
  });

  const seasonalData: ChartDataItem[] = Object.entries(patternsData.seasonal_bookings || {}).map(([season, count]) => ({
    season,
    bookings: count as number
  }));

  const leadTimeData: ChartDataItem[] = Object.entries(patternsData.lead_time_distribution || {}).map(([period, count]) => {
    const labelMapping: { [key: string]: string } = {
      'same_day': 'Same Day',
      '1-3_days': '1-3 Days',
      '4-7_days': '4-7 Days',
      '1-2_weeks': '1-2 Weeks',
      'more_than_2_weeks': '2+ Weeks'
    };
    return {
      period: labelMapping[period] || period,
      count: count as number,
      bookings: count as number
    };
  });

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        👥 Customer Booking Patterns Analytics
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Analyze booking patterns and customer behavior
      </Typography>

      {/* Key Insights Summary Cards */}
      <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
        📊 Pattern Insights at a Glance
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {totalBookings}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Total Bookings
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {peakHour}:00
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Peak Hour
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {weekendRatio}%
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Weekend Booking %
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {mostPopular}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Top Service
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Comprehensive Charts Section */}
      <Paper sx={{ width: '100%' }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          aria-label="patterns tabs"
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab icon={<TimeIcon />} label="Time Patterns" />
          <Tab icon={<TrendingIcon />} label="Service Analysis" />
          <Tab icon={<BehaviorIcon />} label="Booking Behavior" />
          <Tab icon={<LeadTimeIcon />} label="Lead Time Analysis" />
          <Tab icon={<SeasonalIcon />} label="Seasonal Trends" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <PeakAnalysisCard
                  data={hourlyData}
                  title="Hourly Booking Distribution"
                  subtitle="Peak hours analysis with dynamic coloring"
                  xAxisKey="hour"
                  color="primary"
                />
                {hourlyData.length > 0 && (
                  <Alert severity="info" sx={{ mt: 2 }}>
                    💡 <strong>Peak Time</strong>: {hourlyData.reduce((max, item) => item.bookings > max.bookings ? item : max, hourlyData[0]).hour} with {Math.max(...hourlyData.map(d => d.bookings))} bookings. Consider dynamic pricing during peak hours.
                  </Alert>
                )}
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <PeakAnalysisCard
                  data={dailyData}
                  title="Weekly Booking Pattern"
                  subtitle="Daily booking patterns with dynamic coloring"
                  xAxisKey="day"
                  color="success"
                />
                {patternsData.weekend_vs_weekday && (
                  <Alert severity="info" sx={{ mt: 2 }}>
                    💡 <strong>Weekend Focus</strong>: {patternsData.weekend_vs_weekday.weekend_bookings} weekend vs {patternsData.weekend_vs_weekday.weekday_bookings} weekday bookings. Weekend marketing could boost revenue.
                  </Alert>
                )}
              </Box>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <ChartCard
                  title="Service Popularity Distribution"
                  subtitle="Most popular services analysis"
                  type="pie"
                  color="primary"
                  data={serviceData.map(item => ({
                    name: item.name || 'Unknown',
                    value: item.value || 0
                  }))}
                />
                {serviceData.length > 0 && (
                  <Alert severity="info" sx={{ mt: 2 }}>
                    💡 <strong>Service Insight</strong>: {serviceData[0].name} dominates with {serviceData[0].value || 0} bookings. Cross-sell other services to diversify.
                  </Alert>
                )}
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <ChartCard
                  title="Service Analysis"
                  subtitle="Detailed service breakdown"
                  type="bar"
                  color="success"
                  data={serviceData.map(item => ({
                    name: item.name || 'Unknown',
                    value: item.value || 0
                  }))}
                />
                {serviceData.length > 0 && (
                  <Alert severity="success" sx={{ mt: 2 }}>
                    📈 <strong>Service Performance</strong>: Top service {serviceData[0].name} has {serviceData[0].value || 0} bookings. Consider promoting underperforming services.
                  </Alert>
                )}
              </Box>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <ChartCard
                  title="Customer Booking Behavior"
                  subtitle="Lead time distribution analysis"
                  type="pie"
                  color="warning"
                  data={leadTimeData.map(item => ({
                    name: item.period || 'Unknown',
                    value: item.count || 0
                  }))}
                />
                {leadTimeData.length > 0 && (
                  <Alert severity="warning" sx={{ mt: 2 }}>
                    ⚠️ <strong>Booking Urgency</strong>: {Math.round((leadTimeData.find(d => d.period === 'Same Day')?.count || 0) / leadTimeData.reduce((sum, d) => sum + (d.count || 0), 0) * 100)}% of bookings are same-day. Consider implementing advance booking incentives.
                  </Alert>
                )}
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <ChartCard
                  title="Monthly Booking Trends"
                  subtitle="Booking patterns over time"
                  type="line"
                  color="error"
                  data={monthlyData.map(item => ({
                    name: item.month || 'Unknown',
                    value: item.bookings || 0
                  }))}
                />
              </Box>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            📊 Lead Time Deep Dive
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Booking Urgency Analysis
                  </Typography>
                  {leadTimeData.length > 0 && (
                    <Box>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        • Urgent bookings (≤3 days): <strong>{Math.round(((leadTimeData.find(d => d.period === 'Same Day')?.count || 0) + (leadTimeData.find(d => d.period === '1-3 Days')?.count || 0)) / leadTimeData.reduce((sum, d) => sum + (d.count || 0), 0) * 100)}%</strong>
                      </Typography>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        • Planned bookings (&gt;3 days): <strong>{100 - Math.round(((leadTimeData.find(d => d.period === 'Same Day')?.count || 0) + (leadTimeData.find(d => d.period === '1-3 Days')?.count || 0)) / leadTimeData.reduce((sum, d) => sum + (d.count || 0), 0) * 100)}%</strong>
                      </Typography>
                    </Box>
                  )}
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Lead Time Distribution
                  </Typography>
                  <List dense>
                    {leadTimeData.map((item, index) => (
                      <ListItem key={index}>
                        <ListItemText 
                          primary={item.period}
                          secondary={`${item.count} bookings`}
                        />
                      </ListItem>
                    ))}
                  </List>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={4}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <PeakAnalysisCard
                  data={seasonalData}
                  title="Seasonal Booking Patterns"
                  subtitle="Seasonal trends with dynamic coloring"
                  xAxisKey="season"
                  color="secondary"
                />
                {seasonalData.length > 0 && (
                  <Alert severity="info" sx={{ mt: 2 }}>
                    🌅 <strong>Peak Season</strong>: {seasonalData.reduce((max, item) => item.bookings > max.bookings ? item : max, seasonalData[0]).season} with {Math.round(seasonalData.reduce((max, item) => item.bookings > max.bookings ? item : max, seasonalData[0]).bookings / seasonalData.reduce((sum, d) => sum + d.bookings, 0) * 100)}% of bookings. Plan marketing campaigns accordingly.
                  </Alert>
                )}
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <ChartCard
                  title="Seasonal Insights"
                  subtitle="Detailed seasonal analysis"
                  type="pie"
                  color="info"
                  data={seasonalData.map(item => ({
                    name: item.season || 'Unknown',
                    value: item.bookings || 0
                  }))}
                />
                {seasonalData.length > 0 && (
                  <Alert severity="success" sx={{ mt: 2 }}>
                    📊 <strong>Total Seasonal Bookings</strong>: {seasonalData.reduce((sum, d) => sum + d.bookings, 0)} bookings across all seasons. Consider seasonal pricing strategies.
                  </Alert>
                )}
              </Box>
            </Grid>
          </Grid>
        </TabPanel>
      </Paper>

      {/* Recommended Actions Section */}
      <Box sx={{ mt: 4 }}>
        <Typography variant="h6" gutterBottom>
          🎯 Recommended Actions
        </Typography>
        <Card>
          <CardContent>
            <List>
              {totalBookings > 0 && (
                <ListItem>
                  <ListItemIcon>
                    <InsightIcon color="primary" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Peak Hour Optimization"
                    secondary={`Implement dynamic pricing during peak hour (${peakHour}:00) to maximize revenue`}
                  />
                </ListItem>
              )}
              {serviceData.length > 0 && (serviceData[0].value || 0) / serviceData.reduce((sum, d) => sum + (d.value || 0), 0) > 0.4 && (
                <ListItem>
                  <ListItemIcon>
                    <WarningIcon color="warning" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Service Diversification"
                    secondary={`${serviceData[0].name} dominates (${Math.round((serviceData[0].value || 0) / serviceData.reduce((sum, d) => sum + (d.value || 0), 0) * 100)}%). Cross-sell other services to diversify`}
                  />
                </ListItem>
              )}
              {leadTimeData.length > 0 && (leadTimeData.find(d => d.period === 'Same Day')?.count || 0) / leadTimeData.reduce((sum, d) => sum + (d.count || 0), 0) > 0.7 && (
                <ListItem>
                  <ListItemIcon>
                    <LeadTimeIcon color="error" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Advance Booking Incentives"
                    secondary={`${Math.round((leadTimeData.find(d => d.period === 'Same Day')?.count || 0) / leadTimeData.reduce((sum, d) => sum + (d.count || 0), 0) * 100)}% same-day bookings. Offer advance booking discounts`}
                  />
                </ListItem>
              )}
              {weekendRatio > 70 && (
                <ListItem>
                  <ListItemIcon>
                    <SeasonalIcon color="info" />
                  </ListItemIcon>
                  <ListItemText 
                    primary="Weekday Demand Boost"
                    secondary={`${weekendRatio}% weekend bookings. Boost weekday demand with promotions`}
                  />
                </ListItem>
              )}
            </List>
          </CardContent>
        </Card>
      </Box>

      
    </Box>
  );
};
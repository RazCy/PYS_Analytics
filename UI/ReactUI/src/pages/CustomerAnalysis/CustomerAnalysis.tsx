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
  TextField,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  LinearProgress,
  Collapse,
  IconButton,
  CardHeader
} from '@mui/material';
import { 
  People as PeopleIcon,
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon,
  Star as StarIcon,
  Search as SearchIcon,
  FilterList as FilterIcon,
  Insights as InsightsIcon,
  Campaign as CampaignIcon,
  Assessment as AssessmentIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { useDispatch } from 'react-redux';
import { apiService } from '@/services/api';
import { setLoading, addNotification } from '@/store/slices/uiSlice';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ScatterChart, Scatter, Legend } from 'recharts';
import { KPICard } from '@/components/Dashboard/KPICard';
import { ChartCard } from '@/components/Dashboard/ChartCard';

interface CustomerData {
  customer_name: string;
  customer_segment: string;
  explicit_cancel_rate: number;
  f_score: number;
  frequency: number;
  m_score: number;
  monetary: number;
  payment_abandon_rate: number;
  r_score: number;
  recency: number;
  rfm_score: string;
}

interface SegmentInfo {
  emoji: string;
  description: string;
  action: string;
  color: string;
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
      id={`customer-tabpanel-${index}`}
      aria-labelledby={`customer-tab-${index}`}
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

const segmentInfo: { [key: string]: SegmentInfo } = {
  "Champions": { emoji: "🏆", description: "Your best customers - recent, frequent, high-spending", action: "Reward loyalty, ask for referrals", color: "success" },
  "Loyal Customers": { emoji: "💎", description: "Regular customers who spend well", action: "Keep them engaged with exclusive offers", color: "primary" },
  "Potential Loyalists": { emoji: "🌟", description: "Recent customers with good potential", action: "Nurture with targeted campaigns", color: "info" },
  "New Customers": { emoji: "🔰", description: "Recently acquired customers", action: "Welcome campaigns, onboarding", color: "warning" },
  "Promising": { emoji: "📈", description: "Low frequency but spent recently", action: "Increase visit frequency with incentives", color: "info" },
  "Need Attention": { emoji: "⚠️", description: "Below average but still active", action: "Re-engagement campaigns needed", color: "warning" },
  "At Risk": { emoji: "🚨", description: "Haven't visited recently, might churn", action: "Immediate win-back campaigns", color: "error" },
  "Cannot Lose Them": { emoji: "🔥", description: "High-value customers showing signs of leaving", action: "Personal outreach, special offers", color: "error" },
  "Lost": { emoji: "💔", description: "Haven't visited in long time", action: "Aggressive win-back or write-off", color: "default" }
};

const COLORS = [
  '#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', 
  '#9c27b0', '#f44336', '#4caf50', '#ff9800', '#795548',
  '#607d8b', '#e91e63', '#3f51b5', '#009688', '#ff5722',
  '#8bc34a', '#cddc39', '#ffeb3b', '#ffc107', '#ff9800'
];

export const CustomerAnalysis: React.FC = () => {
  const dispatch = useDispatch();
  const [tabValue, setTabValue] = useState(0);
  const [searchTerm, setSearchTerm] = useState('');
  const [segmentFilter, setSegmentFilter] = useState('All');
  const [riskFilter, setRiskFilter] = useState('All');
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [revenueBreakdownExpanded, setRevenueBreakdownExpanded] = useState(false);

  const { data, isLoading, error } = useQuery(
    'rfm-analysis',
    () => apiService.getRFMAnalysis(),
    {
      onSuccess: (data) => {
        console.log('📊 RFM Analysis data loaded from API:', data);
        dispatch(addNotification({
          type: 'success',
          title: 'Success',
          message: 'RFM analysis data loaded successfully',
        }));
      },
      onError: (error) => {
        console.error('❌ RFM Analysis data load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load RFM analysis data',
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

  const handleChangePage = (event: unknown, newPage: number) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event: React.ChangeEvent<HTMLInputElement>) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  };

  const handleRevenueBreakdownToggle = () => {
    setRevenueBreakdownExpanded(!revenueBreakdownExpanded);
  };

  if (isLoading) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          🎯 RFM Customer Intelligence Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Understanding your customers through Recency, Frequency, and Monetary analysis
        </Typography>
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
          <CircularProgress size={60} />
          <Typography variant="h6" sx={{ ml: 2 }}>
            Loading RFM analysis data...
          </Typography>
        </Box>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2, textAlign: 'center' }}>
          Fetching customer data and performing RFM analysis
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          🎯 RFM Customer Intelligence Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
          Understanding your customers through Recency, Frequency, and Monetary analysis
        </Typography>
        <Alert severity="error" sx={{ mb: 2 }}>
          <Typography variant="h6" gutterBottom>
            Failed to Load RFM Analysis Data
          </Typography>
          <Typography variant="body2">
            Unable to connect to the API or retrieve customer data. Please check your connection and try again.
          </Typography>
        </Alert>
        <Typography variant="body2" color="text.secondary">
          Error Details: {error instanceof Error ? error.message : 'Unknown error occurred'}
        </Typography>
      </Box>
    );
  }

  // Handle API response - extract data from ApiResponse structure
  const rawData = data?.data || data;
  const customerData: CustomerData[] = (rawData && Array.isArray(rawData)) 
    ? rawData as CustomerData[]
    : [];

  // Calculate metrics
  const totalCustomers = customerData.length;
  const avgSpend = customerData.reduce((sum, customer) => sum + customer.monetary, 0) / totalCustomers;
  const highValueCustomers = customerData.filter(c => c.m_score >= 4).length;
  const atRiskCustomers = customerData.filter(c => c.r_score <= 2).length;

  // Segment analysis
  const segmentCounts = customerData.reduce((acc, customer) => {
    acc[customer.customer_segment] = (acc[customer.customer_segment] || 0) + 1;
    return acc;
  }, {} as { [key: string]: number });

  const segmentData = Object.entries(segmentCounts).map(([segment, count]) => ({
    name: segment,
    value: count,
    percentage: (count / totalCustomers * 100).toFixed(1)
  }));

  // Revenue analysis
  const segmentRevenue = customerData.reduce((acc, customer) => {
    if (!acc[customer.customer_segment]) {
      acc[customer.customer_segment] = { total: 0, count: 0, customers: [] };
    }
    acc[customer.customer_segment].total += customer.monetary;
    acc[customer.customer_segment].count += 1;
    acc[customer.customer_segment].customers.push(customer);
    return acc;
  }, {} as { [key: string]: { total: number; count: number; customers: CustomerData[] } });

  const revenueData = Object.entries(segmentRevenue).map(([segment, data]) => ({
    segment,
    totalRevenue: data.total,
    avgRevenue: data.total / data.count,
    customerCount: data.count,
    revenuePercentage: (data.total / customerData.reduce((sum, c) => sum + c.monetary, 0) * 100).toFixed(1)
  }));

  // Filter customers
  const filteredCustomers = customerData.filter(customer => {
    const matchesSearch = customer.customer_name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesSegment = segmentFilter === 'All' || customer.customer_segment === segmentFilter;
    const matchesRisk = riskFilter === 'All' || 
      (riskFilter === 'High Risk (R≤2)' && customer.r_score <= 2) ||
      (riskFilter === 'Safe (R≥3)' && customer.r_score >= 3);
    
    return matchesSearch && matchesSegment && matchesRisk;
  });

  // Pagination
  const paginatedCustomers = filteredCustomers.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage
  );

  // Risk level calculation
  const calculateRiskLevel = (customer: CustomerData) => {
    const recency = customer.recency;
    const rScore = customer.r_score;
    const segment = customer.customer_segment;
    const frequency = customer.frequency;
    const monetary = customer.monetary;

    if (recency > 30) return "🔴 Critical Risk";
    if (recency > 14) return "🔴 High Risk";
    if (recency > 7) return "🟡 Medium Risk";
    if (recency > 3) return "🟠 Watch";
    return "🟢 Safe";
  };

  // Get unique segments for filter
  const uniqueSegments = Array.from(new Set(customerData.map(c => c.customer_segment)));

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        🎯 RFM Customer Intelligence Dashboard
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
        Understanding your customers through Recency, Frequency, and Monetary analysis
      </Typography>
      
   

      {/* Business Summary Cards */}
      <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
        📊 Customer Portfolio at a Glance
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Total Customers"
            value={totalCustomers}
            change={0}
            format="number"
            icon="👥"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Avg Customer Value"
            value={avgSpend}
            change={0}
            format="currency"
            icon="💰"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="High Value Customers"
            value={highValueCustomers}
            change={0}
            format="number"
            icon="⭐"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="At Risk Customers"
            value={atRiskCustomers}
            change={0}
            format="number"
            icon="⚠️"
            color="error"
          />
        </Grid>
      </Grid>

      {/* Comprehensive Analysis Section */}
      <Paper sx={{ width: '100%' }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          aria-label="customer analysis tabs"
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab icon={<AssessmentIcon />} label="Segments Overview" />
          <Tab icon={<PeopleIcon />} label="Customer Details" />
          <Tab icon={<TrendingUpIcon />} label="Revenue Analysis" />
          <Tab icon={<CampaignIcon />} label="Action Plan" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Customer Segment Distribution
              </Typography>
              <Box sx={{ height: 550 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={segmentData}
                      cx="50%"
                      cy="50%"
                      labelLine={true}
                      label={({ name, percentage }) => percentage > 3 ? `${name} ${percentage}%` : ''}
                      outerRadius={100}
                      innerRadius={30}
                      fill="#8884d8"
                      dataKey="value"
                      paddingAngle={2}
                    >
                      {segmentData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(value, name) => [`${value} customers`, 'Count']}
                      labelFormatter={(label) => `Segment: ${label}`}
                    />
                    <Legend 
                      verticalAlign="bottom" 
                      height={60}
                      wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }}
                      formatter={(value) => value.length > 15 ? value.substring(0, 15) + '...' : value}
                      layout="horizontal"
                      align="center"
                    />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', maxHeight: 500, overflow: 'auto' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Segment Insights
                  </Typography>
                  <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                    {segmentData
                      .sort((a, b) => b.value - a.value) // Sort by count descending
                      .map((segment, index) => {
                        const info = segmentInfo[segment.name] || { emoji: "📊", description: "Customer segment", action: "Monitor", color: "default" };
                        return (
                          <ListItem key={index} sx={{ flexDirection: 'column', alignItems: 'flex-start', mb: 2, px: 0 }}>
                            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1, width: '100%' }}>
                              <Box
                                sx={{
                                  width: 12,
                                  height: 12,
                                  borderRadius: '50%',
                                  backgroundColor: COLORS[index % COLORS.length],
                                  mr: 1,
                                  flexShrink: 0
                                }}
                              />
                              <Typography variant="subtitle1" fontWeight="bold" sx={{ flex: 1, fontSize: '0.9rem' }}>
                                {segment.name}
                              </Typography>
                              <Typography variant="body2" color="text.secondary" sx={{ ml: 1, fontSize: '0.8rem' }}>
                                {segment.value} ({segment.percentage}%)
                              </Typography>
                            </Box>
                            <Typography variant="body2" color="text.secondary" sx={{ mb: 1, fontSize: '0.8rem' }}>
                              <strong>Description:</strong> {info.description}
                            </Typography>
                            <Typography variant="body2" color="primary" sx={{ fontSize: '0.8rem' }}>
                              <strong>Action:</strong> {info.action}
                            </Typography>
                            {index < segmentData.length - 1 && <Divider sx={{ width: '100%', mt: 1 }} />}
                          </ListItem>
                        );
                      })}
                  </List>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Typography variant="h6" gutterBottom>
            👥 Individual Customer Analysis
          </Typography>
          
          {/* Search and Filter Controls */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                label="🔍 Search Customer"
                placeholder="Enter customer name..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
                }}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <FormControl fullWidth>
                <InputLabel>Filter by Segment</InputLabel>
                <Select
                  value={segmentFilter}
                  label="Filter by Segment"
                  onChange={(e) => setSegmentFilter(e.target.value)}
                >
                  <MenuItem value="All">All Segments</MenuItem>
                  {uniqueSegments.map((segment) => (
                    <MenuItem key={segment} value={segment}>{segment}</MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={4}>
              <FormControl fullWidth>
                <InputLabel>Filter by Risk Level</InputLabel>
                <Select
                  value={riskFilter}
                  label="Filter by Risk Level"
                  onChange={(e) => setRiskFilter(e.target.value)}
                >
                  <MenuItem value="All">All Risk Levels</MenuItem>
                  <MenuItem value="High Risk (R≤2)">High Risk (R≤2)</MenuItem>
                  <MenuItem value="Safe (R≥3)">Safe (R≥3)</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>

          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Showing {filteredCustomers.length} customers
          </Typography>

          {/* Customer Table */}
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Customer Name</TableCell>
                  <TableCell>Segment</TableCell>
                  <TableCell>Last Visit</TableCell>
                  <TableCell>Visit Pattern</TableCell>
                  <TableCell>Spending Level</TableCell>
                  <TableCell>Risk Level</TableCell>
                  <TableCell>Monetary (₹)</TableCell>
                  <TableCell>Frequency</TableCell>
                  <TableCell>RFM Score</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {paginatedCustomers.map((customer, index) => (
                  <TableRow key={index}>
                    <TableCell>{customer.customer_name}</TableCell>
                    <TableCell>
                      <Chip 
                        label={customer.customer_segment}
                        color={segmentInfo[customer.customer_segment]?.color as any || 'default'}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      {customer.recency === 0 ? 'Today' : `${customer.recency} days ago`}
                    </TableCell>
                    <TableCell>
                      {customer.frequency >= 20 ? 'Very Frequent' : 
                       customer.frequency >= 10 ? 'Regular' : 
                       customer.frequency >= 5 ? 'Occasional' : 'Rare'}
                    </TableCell>
                    <TableCell>
                      {customer.monetary >= 5000 ? 'High Spender' : 
                       customer.monetary >= 3000 ? 'Medium Spender' : 'Low Spender'}
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={calculateRiskLevel(customer)}
                        color={customer.r_score <= 2 ? 'error' : customer.r_score <= 3 ? 'warning' : 'success'}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>₹{customer.monetary}</TableCell>
                    <TableCell>{customer.frequency}</TableCell>
                    <TableCell>
                      <Chip label={customer.rfm_score} variant="outlined" size="small" />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <TablePagination
              rowsPerPageOptions={[5, 10, 25]}
              component="div"
              count={filteredCustomers.length}
              rowsPerPage={rowsPerPage}
              page={page}
              onPageChange={handleChangePage}
              onRowsPerPageChange={handleChangeRowsPerPage}
            />
          </TableContainer>

          {/* Customer Spotlight */}
          {filteredCustomers.length > 0 && (
            <Box sx={{ mt: 3 }}>
              <Typography variant="h6" gutterBottom>
                🎯 Customer Spotlight
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Card sx={{ bgcolor: 'info.light', color: 'info.contrastText' }}>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>
                        💰 Highest Value Customer
                      </Typography>
                      {(() => {
                        const topCustomer = filteredCustomers.reduce((max, customer) => 
                          customer.monetary > max.monetary ? customer : max
                        );
                        return (
                          <>
                            <Typography variant="body1"><strong>Name:</strong> {topCustomer.customer_name}</Typography>
                            <Typography variant="body1"><strong>Segment:</strong> {topCustomer.customer_segment}</Typography>
                            <Typography variant="body1"><strong>Total Spent:</strong> ₹{topCustomer.monetary}</Typography>
                            <Typography variant="body1"><strong>Bookings:</strong> {topCustomer.frequency} times</Typography>
                            <Typography variant="body1"><strong>Last Visit:</strong> {topCustomer.recency} days ago</Typography>
                          </>
                        );
                      })()}
                    </CardContent>
                  </Card>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Card sx={{ bgcolor: 'warning.light', color: 'warning.contrastText' }}>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>
                        🚨 At-Risk Valuable Customer
                      </Typography>
                      {(() => {
                        const atRiskValuable = filteredCustomers
                          .filter(c => c.r_score <= 2 && c.monetary >= 100)
                          .reduce((max, customer) => customer.monetary > max.monetary ? customer : max, 
                            { monetary: 0, customer_name: 'None', customer_segment: '', recency: 0 });
                        
                        if (atRiskValuable.monetary > 0) {
                          return (
                            <>
                              <Typography variant="body1"><strong>Name:</strong> {atRiskValuable.customer_name}</Typography>
                              <Typography variant="body1"><strong>Segment:</strong> {atRiskValuable.customer_segment}</Typography>
                              <Typography variant="body1"><strong>Total Spent:</strong> ₹{atRiskValuable.monetary}</Typography>
                              <Typography variant="body1"><strong>Last Visit:</strong> {atRiskValuable.recency} days ago</Typography>
                              <Typography variant="body1" sx={{ mt: 1, fontWeight: 'bold' }}>
                                Action: Immediate personal outreach required!
                              </Typography>
                            </>
                          );
                        } else {
                          return <Typography variant="body1">No at-risk valuable customers found</Typography>;
                        }
                      })()}
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            </Box>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <ChartCard
                title="Revenue Contribution by Segment"
                subtitle="Total revenue generated by each customer segment"
                type="bar"
                data={revenueData.map(item => ({
                  name: item.segment,
                  value: item.totalRevenue
                }))}
                color="primary"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <ChartCard
                title="Average Customer Value by Segment"
                subtitle="Average spending per customer in each segment"
                type="bar"
                data={revenueData.map(item => ({
                  name: item.segment,
                  value: item.avgRevenue
                }))}
                color="success"
              />
            </Grid>
          </Grid>

          {/* Revenue Insights */}
          <Card sx={{ mt: 3 }}>
            <CardHeader
              title="Revenue Breakdown"
              subheader="Detailed revenue analysis by customer segment"
              action={
                <IconButton
                  onClick={handleRevenueBreakdownToggle}
                  aria-label="expand revenue breakdown"
                  sx={{ transform: revenueBreakdownExpanded ? 'rotate(180deg)' : 'rotate(0deg)', transition: 'transform 0.3s' }}
                >
                  {revenueBreakdownExpanded ? <ExpandLessIcon /> : <ExpandMoreIcon />}
                </IconButton>
              }
            />
            <Collapse in={revenueBreakdownExpanded} timeout="auto" unmountOnExit>
              <CardContent>
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Segment</TableCell>
                        <TableCell>Total Revenue (₹)</TableCell>
                        <TableCell>Avg Revenue (₹)</TableCell>
                        <TableCell>Customer Count</TableCell>
                        <TableCell>Revenue %</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {revenueData.map((segment, index) => (
                        <TableRow key={index}>
                          <TableCell>{segment.segment}</TableCell>
                          <TableCell>₹{segment.totalRevenue.toFixed(0)}</TableCell>
                          <TableCell>₹{segment.avgRevenue.toFixed(0)}</TableCell>
                          <TableCell>{segment.customerCount}</TableCell>
                          <TableCell>{segment.revenuePercentage}%</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Collapse>
          </Card>

          {/* Key Insights */}
          {revenueData.length > 0 && (
            <Alert severity="info" sx={{ mt: 2 }}>
              <Typography variant="h6" gutterBottom>
                Revenue Insights
              </Typography>
              <Typography variant="body2">
                <strong>Top Revenue Generator:</strong> {revenueData.reduce((max, s) => s.totalRevenue > max.totalRevenue ? s : max).segment} 
                (₹{revenueData.reduce((max, s) => s.totalRevenue > max.totalRevenue ? s : max).totalRevenue.toFixed(0)} - 
                {revenueData.reduce((max, s) => s.totalRevenue > max.totalRevenue ? s : max).revenuePercentage}%)
              </Typography>
              <Typography variant="body2">
                <strong>Highest Average Spender:</strong> {revenueData.reduce((max, s) => s.avgRevenue > max.avgRevenue ? s : max).segment} 
                (₹{revenueData.reduce((max, s) => s.avgRevenue > max.avgRevenue ? s : max).avgRevenue.toFixed(0)} per customer)
              </Typography>
              <Typography variant="body2">
                <strong>Total Portfolio Value:</strong> ₹{revenueData.reduce((sum, s) => sum + s.totalRevenue, 0).toFixed(0)}
              </Typography>
            </Alert>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            Actionable Business Strategies
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                🚨 Immediate Actions Required
              </Typography>
              
              {/* Cannot Lose Them */}
              {(() => {
                const cannotLose = customerData.filter(c => c.customer_segment === 'Cannot Lose Them');
                return cannotLose.length > 0 ? (
                  <Alert severity="error" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      🔥 URGENT - Cannot Lose Customers ({cannotLose.length})
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      These high-value customers are at risk of leaving:
                    </Typography>
                    {cannotLose.map((customer, index) => (
                      <Typography key={index} variant="body2">
                        • {customer.customer_name} - ₹{customer.monetary} value, {customer.recency} days absent
                      </Typography>
                    ))}
                    <Typography variant="body2" sx={{ mt: 1, fontWeight: 'bold' }}>
                      Action: Personal call/visit, exclusive offers, VIP treatment
                    </Typography>
                  </Alert>
                ) : null;
              })()}

              {/* At Risk */}
              {(() => {
                const atRisk = customerData.filter(c => c.customer_segment === 'At Risk');
                return atRisk.length > 0 ? (
                  <Alert severity="warning" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      ⚠️ At Risk Customers ({atRisk.length})
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Regular customers showing warning signs.
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action: Win-back campaigns, special discounts
                    </Typography>
                  </Alert>
                ) : null;
              })()}

              {/* Lost */}
              {(() => {
                const lost = customerData.filter(c => c.customer_segment === 'Lost');
                return lost.length > 0 ? (
                  <Alert severity="info" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      💔 Lost Customers ({lost.length})
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action: Final win-back attempt or remove from active marketing
                    </Typography>
                  </Alert>
                ) : null;
              })()}
            </Grid>

            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                📈 Growth Opportunities
              </Typography>
              
              {/* Potential Loyalists */}
              {(() => {
                const potential = customerData.filter(c => c.customer_segment === 'Potential Loyalists');
                return potential.length > 0 ? (
                  <Alert severity="success" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      🌟 Potential Loyalists ({potential.length})
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Recent customers with growth potential.
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action: Loyalty program enrollment, frequency incentives
                    </Typography>
                  </Alert>
                ) : null;
              })()}

              {/* Promising */}
              {(() => {
                const promising = customerData.filter(c => c.customer_segment === 'Promising');
                return promising.length > 0 ? (
                  <Alert severity="success" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      📈 Promising Customers ({promising.length})
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Low frequency but recent engagement.
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action: Visit frequency campaigns, package deals
                    </Typography>
                  </Alert>
                ) : null;
              })()}

              {/* Champions */}
              {(() => {
                const champions = customerData.filter(c => c.customer_segment === 'Champions');
                return champions.length > 0 ? (
                  <Alert severity="success" sx={{ mb: 2 }}>
                    <Typography variant="h6" gutterBottom>
                      🏆 Champions ({champions.length})
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Your best advocates.
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action: Referral programs, testimonials, VIP events
                    </Typography>
                  </Alert>
                ) : null;
              })()}
            </Grid>
          </Grid>

          {/* Campaign Recommendations */}
          <Box sx={{ mt: 3 }}>
            <Typography variant="h6" gutterBottom>
              📧 Recommended Marketing Campaigns
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      🎯 Retention Campaign
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Target: {customerData.filter(c => c.r_score <= 2).length} at-risk customers
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Message: 'We miss you!' + discount
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Timeline: This week
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      💎 Loyalty Boost Campaign
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Target: {customerData.filter(c => c.f_score <= 3).length} infrequent visitors
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Message: Package deals, punch cards
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Timeline: Next 2 weeks
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      🏆 VIP Treatment Campaign
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Target: {customerData.filter(c => c.m_score >= 4).length} high-value customers
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      Message: Exclusive perks, early access
                    </Typography>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Timeline: Ongoing
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Box>
        </TabPanel>
      </Paper>

    </Box>
  );
};
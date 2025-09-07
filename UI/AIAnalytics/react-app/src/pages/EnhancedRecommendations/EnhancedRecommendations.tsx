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
  LinearProgress,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Badge
} from '@mui/material';
import { 
  Psychology as PsychologyIcon,
  TrendingUp as TrendingUpIcon,
  Warning as WarningIcon,
  Star as StarIcon,
  Campaign as CampaignIcon,
  Assessment as AssessmentIcon,
  Timeline as TimelineIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Info as InfoIcon,
  ExpandMore as ExpandMoreIcon,
  PlayArrow as PlayArrowIcon,
  Schedule as ScheduleIcon,
  MonetizationOn as MonetizationOnIcon
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { useDispatch } from 'react-redux';
import { apiService } from '@/services/api';
import { setLoading, addNotification } from '@/store/slices/uiSlice';

interface Recommendation {
  action: string;
  impact: string;
  issue: string;
  priority_category: string;
  priority_score: number;
  timeline: string;
}

interface RecommendationsByCategory {
  critical: Recommendation[];
  high_priority: Recommendation[];
  opportunities: Recommendation[];
  operational: Recommendation[];
  strategic: Recommendation[];
  customer_education: Recommendation[];
}

interface Summary {
  critical_issues: number;
  estimated_revenue_impact: number;
  growth_opportunities: number;
  high_priority_items: number;
  parameters_used: any;
  quick_wins: number;
  top_3_actions: Recommendation[];
  total_recommendations: number;
}

interface EnhancedRecommendationsData {
  prioritized_recommendations: Recommendation[];
  recommendations_by_category: RecommendationsByCategory;
  request_parameters: any;
  summary: Summary;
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
      id={`recommendations-tabpanel-${index}`}
      aria-labelledby={`recommendations-tab-${index}`}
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

const priorityConfig = {
  'critical': { color: '#ff4b4b', emoji: '🚨', badge: 'CRITICAL', severity: 'error' as const },
  'high_priority': { color: '#ff8c00', emoji: '⚠️', badge: 'HIGH PRIORITY', severity: 'warning' as const },
  'opportunities': { color: '#00cc88', emoji: '📈', badge: 'OPPORTUNITY', severity: 'success' as const },
  'operational': { color: '#0066cc', emoji: '⚙️', badge: 'OPERATIONAL', severity: 'info' as const },
  'strategic': { color: '#8a2be2', emoji: '🎯', badge: 'STRATEGIC', severity: 'info' as const },
  'customer_education': { color: '#9c27b0', emoji: '🎓', badge: 'EDUCATION', severity: 'info' as const }
};

export const EnhancedRecommendations: React.FC = () => {
  const dispatch = useDispatch();
  const [tabValue, setTabValue] = useState(0);
  const [expandedRecommendation, setExpandedRecommendation] = useState<string | false>(false);

  const { data, isLoading, error } = useQuery(
    'enhanced-recommendations',
    () => apiService.getEnhancedRecommendations(),
    {
      onSuccess: (data) => {
        console.log('📊 Enhanced Recommendations data loaded from API:', data);
        dispatch(addNotification({
          type: 'success',
          title: 'Success',
          message: 'Enhanced recommendations data loaded successfully',
        }));
      },
      onError: (error) => {
        console.error('❌ Enhanced Recommendations data load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load enhanced recommendations data',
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

  const handleRecommendationChange = (panel: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
    setExpandedRecommendation(isExpanded ? panel : false);
  };

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress />
        <Typography variant="h6" sx={{ ml: 2 }}>
          🤖 AI is analyzing your business data and generating personalized recommendations...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error">
          Failed to load enhanced recommendations data. Please check your API connection.
        </Alert>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Error: {error instanceof Error ? error.message : 'Unknown error occurred'}
        </Typography>
      </Box>
    );
  }

  // Handle API response - extract data from ApiResponse structure
  const rawData = data?.data || data;
  const recommendationsData: EnhancedRecommendationsData = (rawData && typeof rawData === 'object' && 'summary' in rawData) 
    ? rawData as EnhancedRecommendationsData
    : {
        prioritized_recommendations: [],
        recommendations_by_category: {
          critical: [],
          high_priority: [],
          opportunities: [],
          operational: [],
          strategic: [],
          customer_education: []
        },
        request_parameters: {},
        summary: {
          critical_issues: 0,
          estimated_revenue_impact: 0,
          growth_opportunities: 0,
          high_priority_items: 0,
          parameters_used: {},
          quick_wins: 0,
          top_3_actions: [],
          total_recommendations: 0
        }
      };

  const { summary, prioritized_recommendations, recommendations_by_category } = recommendationsData;

  // Get active categories with recommendations
  const activeCategories = Object.entries(recommendations_by_category)
    .filter(([_, items]) => items && items.length > 0)
    .map(([category, items]) => ({ category, items, count: items.length }));

  const getPriorityIcon = (category: string) => {
    const config = priorityConfig[category as keyof typeof priorityConfig] || priorityConfig.operational;
    return config.emoji;
  };

  const getPriorityColor = (category: string) => {
    const config = priorityConfig[category as keyof typeof priorityConfig] || priorityConfig.operational;
    return config.color;
  };

  const getPrioritySeverity = (category: string) => {
    const config = priorityConfig[category as keyof typeof priorityConfig] || priorityConfig.operational;
    return config.severity;
  };

  const renderRecommendationCard = (recommendation: Recommendation, index: number, isPriority = false) => {
    const config = priorityConfig[recommendation.priority_category as keyof typeof priorityConfig] || priorityConfig.operational;
    
    return (
      <Card 
        key={index} 
        sx={{ 
          mb: 2, 
          borderLeft: `6px solid ${config.color}`,
          background: isPriority ? 'linear-gradient(90deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%)' : 'inherit',
          boxShadow: isPriority ? '0 4px 8px rgba(0,0,0,0.1)' : '0 2px 4px rgba(0,0,0,0.1)'
        }}
      >
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" sx={{ color: config.color, fontWeight: 'bold' }}>
              {config.emoji} Action #{index + 1}: {recommendation.issue}
            </Typography>
            <Chip 
              label={config.badge} 
              sx={{ 
                backgroundColor: config.color, 
                color: 'white',
                fontWeight: 'bold'
              }} 
            />
          </Box>
          
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                🎯 What You Need to Do:
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {recommendation.action}
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                💡 Business Impact:
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {recommendation.impact}
              </Typography>
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                ⏰ Timeline:
              </Typography>
              <Alert 
                severity={
                  recommendation.timeline.toLowerCase().includes('immediate') || 
                  recommendation.timeline.toLowerCase().includes('week') ? 'error' : 
                  recommendation.timeline.toLowerCase().includes('month') ? 'warning' : 'info'
                }
                sx={{ mt: 1 }}
              >
                {recommendation.timeline}
              </Alert>
            </Grid>
          </Grid>
        </CardContent>
      </Card>
    );
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        🎯 AI-Powered Business Recommendations
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Transform your booking data into actionable business strategies
      </Typography>

      {/* Business Health Dashboard */}
      <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
        📊 Business Health Dashboard
      </Typography>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {summary.total_recommendations}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Total Insights
              </Typography>
              <Typography variant="caption" color="success.main">
                📈 Analysis Complete
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="h4" color={summary.critical_issues > 0 ? 'error' : 'success'}>
                {summary.critical_issues}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                🚨 Critical Issues
              </Typography>
              <Typography variant="caption" color={summary.critical_issues > 0 ? 'error' : 'success'}>
                {summary.critical_issues > 0 ? 'Immediate Action Required' : 'All Clear ✅'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="h4" color={summary.high_priority_items > 0 ? 'warning' : 'success'}>
                {summary.high_priority_items}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                ⚠️ High Priority
              </Typography>
              <Typography variant="caption" color={summary.high_priority_items > 0 ? 'warning' : 'success'}>
                {summary.high_priority_items > 0 ? 'Action Needed' : 'Good Status 👍'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {summary.growth_opportunities}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                📈 Growth Opportunities
              </Typography>
              <Typography variant="caption" color="primary">
                {summary.growth_opportunities > 0 ? 'Revenue Potential' : 'Optimized'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={2.4}>
          <Card>
            <CardContent>
              <Typography variant="h4" color="primary">
                {summary.quick_wins}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                ⚡ Quick Wins
              </Typography>
              <Typography variant="caption" color="primary">
                {summary.quick_wins > 0 ? 'Fast Implementation' : 'Strategic Focus'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Revenue Impact Highlight */}
      {summary.estimated_revenue_impact > 0 ? (
        <Alert severity="success" sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            💰 Potential Revenue Boost: ₹{summary.estimated_revenue_impact.toFixed(0)}
          </Typography>
          <Typography variant="body2">
            By implementing these AI recommendations, you could potentially increase your revenue by ₹{summary.estimated_revenue_impact.toFixed(0)}!
          </Typography>
        </Alert>
      ) : (
        <Alert severity="info" sx={{ mb: 3 }}>
          <Typography variant="body2">
            📊 Your business appears well-optimized! Focus on the strategic recommendations for continued growth.
          </Typography>
        </Alert>
      )}

      {/* Urgent Actions Alert */}
      {prioritized_recommendations.some(action => action.priority_category === 'critical') && (
        <Alert severity="error" sx={{ mb: 3 }}>
          <Typography variant="h6">
            🚨 URGENT: Critical business issues detected that require immediate attention!
          </Typography>
        </Alert>
      )}

      {/* Priority Actions Section */}
      <Typography variant="h6" gutterBottom sx={{ mb: 2 }}>
        🔥 Priority Actions for Maximum Impact
      </Typography>
      
      {prioritized_recommendations.length > 0 ? (
        <Box sx={{ mb: 4 }}>
          {prioritized_recommendations.map((recommendation, index) => 
            renderRecommendationCard(recommendation, index, true)
          )}
        </Box>
      ) : (
        <Alert severity="success" sx={{ mb: 4 }}>
          🎉 Excellent! No immediate actions required. Your business is running smoothly!
        </Alert>
      )}

      {/* Detailed Analysis Tabs */}
      <Paper sx={{ width: '100%' }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          aria-label="recommendations analysis tabs"
          variant="scrollable"
          scrollButtons="auto"
        >
          {activeCategories.map(({ category, count }) => (
            <Tab 
              key={category}
              icon={<Badge badgeContent={count} color="primary">{getPriorityIcon(category)}</Badge>}
              label={category.replace('_', ' ').toUpperCase()}
            />
          ))}
        </Tabs>

        {activeCategories.map(({ category, items }, index) => (
          <TabPanel key={category} value={tabValue} index={index}>
            <Typography variant="h6" gutterBottom>
              {getPriorityIcon(category)} {category.replace('_', ' ').toUpperCase()} Analysis
            </Typography>
            
            <Alert severity={getPrioritySeverity(category)} sx={{ mb: 3 }}>
              <Typography variant="body2">
                💡 {(() => {
                  const descriptions = {
                    'critical': "Issues that require immediate attention to prevent revenue loss or customer dissatisfaction.",
                    'high_priority': "Important improvements that should be addressed within the next few weeks.",
                    'opportunities': "Growth strategies to increase revenue and expand your business.",
                    'operational': "Day-to-day optimizations to improve efficiency and customer experience.",
                    'strategic': "Long-term planning recommendations for sustainable business growth.",
                    'customer_education': "Educational initiatives to improve customer understanding and engagement."
                  };
                  return descriptions[category as keyof typeof descriptions] || "Business recommendations for this category.";
                })()}
              </Typography>
            </Alert>

            {items.map((recommendation: Recommendation, recIndex: number) => (
              <Accordion 
                key={recIndex}
                expanded={expandedRecommendation === `${category}-${recIndex}`}
                onChange={handleRecommendationChange(`${category}-${recIndex}`)}
                sx={{ mb: 2 }}
              >
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
                    <Typography variant="h6" sx={{ flexGrow: 1 }}>
                      Recommendation {recIndex + 1}: {recommendation.issue}
                    </Typography>
                    <Chip 
                      label={priorityConfig[recommendation.priority_category as keyof typeof priorityConfig]?.badge || 'PRIORITY'}
                      color={getPrioritySeverity(recommendation.priority_category)}
                      size="small"
                      sx={{ ml: 2 }}
                    />
                  </Box>
                </AccordionSummary>
                <AccordionDetails>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={8}>
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                        📋 Issue Identified:
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 2, fontStyle: 'italic' }}>
                        {recommendation.issue}
                      </Typography>
                      
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                        🎯 Recommended Solution:
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                        {recommendation.action}
                      </Typography>
                      
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                        💎 Expected Business Impact:
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {recommendation.impact}
                      </Typography>
                    </Grid>
                    <Grid item xs={12} md={4}>
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                        ⏱️ Implementation Time:
                      </Typography>
                      <Alert 
                        severity={
                          recommendation.timeline.toLowerCase().includes('week') || 
                          recommendation.timeline.toLowerCase().includes('immediate') ? 'error' : 
                          recommendation.timeline.toLowerCase().includes('month') ? 'warning' : 'info'
                        }
                        sx={{ mb: 2 }}
                      >
                        {recommendation.timeline}
                      </Alert>
                      
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 'bold' }}>
                        Priority Level:
                      </Typography>
                      <Chip 
                        label={priorityConfig[recommendation.priority_category as keyof typeof priorityConfig]?.badge || 'PRIORITY'}
                        color={getPrioritySeverity(recommendation.priority_category)}
                        sx={{ mb: 2 }}
                      />
                      
                      <Button 
                        variant="contained" 
                        startIcon={<PlayArrowIcon />}
                        sx={{ width: '100%' }}
                      >
                        Start Implementation
                      </Button>
                    </Grid>
                  </Grid>
                </AccordionDetails>
              </Accordion>
            ))}
          </TabPanel>
        ))}
      </Paper>

      {/* Implementation Roadmap */}
      <Box sx={{ mt: 4 }}>
        <Typography variant="h6" gutterBottom>
          🗺️ Your Implementation Roadmap
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Follow this timeline to systematically improve your business
        </Typography>

        <Stepper orientation="vertical">
          <Step active>
            <StepLabel>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Typography variant="h6" sx={{ mr: 1 }}>🔥</Typography>
                <Typography variant="h6">This Week - Immediate Actions</Typography>
                <Chip label={prioritized_recommendations.filter(r => r.timeline.toLowerCase().includes('week')).length} color="error" sx={{ ml: 2 }} />
              </Box>
            </StepLabel>
            <StepContent>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Start these actions immediately for quick impact
              </Typography>
              {prioritized_recommendations
                .filter(r => r.timeline.toLowerCase().includes('week'))
                .map((rec, index) => (
                  <Card key={index} sx={{ mb: 1, p: 2 }}>
                    <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                      Action {index + 1}: {rec.issue}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {rec.action}
                    </Typography>
                  </Card>
                ))}
            </StepContent>
          </Step>

          <Step>
            <StepLabel>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Typography variant="h6" sx={{ mr: 1 }}>⚡</Typography>
                <Typography variant="h6">Weeks 2-4 - Short-term Improvements</Typography>
                <Chip label="Plan ahead" color="warning" sx={{ ml: 2 }} />
              </Box>
            </StepLabel>
            <StepContent>
              <Typography variant="body2" color="text.secondary">
                Plan and execute these within the next month
              </Typography>
            </StepContent>
          </Step>

          <Step>
            <StepLabel>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Typography variant="h6" sx={{ mr: 1 }}>📈</Typography>
                <Typography variant="h6">Months 2-3 - Medium-term Strategy</Typography>
                <Chip label="Strategic" color="info" sx={{ ml: 2 }} />
              </Box>
            </StepLabel>
            <StepContent>
              <Typography variant="body2" color="text.secondary">
                Strategic improvements for sustained growth
              </Typography>
            </StepContent>
          </Step>

          <Step>
            <StepLabel>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Typography variant="h6" sx={{ mr: 1 }}>🎯</Typography>
                <Typography variant="h6">Long-term - Future Planning</Typography>
                <Chip label="Future" color="primary" sx={{ ml: 2 }} />
              </Box>
            </StepLabel>
            <StepContent>
              <Typography variant="body2" color="text.secondary">
                Long-term initiatives for competitive advantage
              </Typography>
            </StepContent>
          </Step>
        </Stepper>
      </Box>

      {/* Export and Action Buttons */}
      <Box sx={{ mt: 4 }}>
        <Typography variant="h6" gutterBottom>
          📥 Export & Actions
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <Button
              variant="contained"
              startIcon={<CampaignIcon />}
              fullWidth
              onClick={() => {
                // Generate action plan
                const actionPlan = prioritized_recommendations.map((rec, index) => ({
                  'Action #': index + 1,
                  'Issue': rec.issue,
                  'Action': rec.action,
                  'Impact': rec.impact,
                  'Timeline': rec.timeline,
                  'Priority': rec.priority_category
                }));
                
                const csvContent = [
                  Object.keys(actionPlan[0] || {}).join(','),
                  ...actionPlan.map(item => Object.values(item).join(','))
                ].join('\n');
                
                const blob = new Blob([csvContent], { type: 'text/csv' });
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `ai_recommendations_${new Date().toISOString().split('T')[0]}.csv`;
                a.click();
                window.URL.revokeObjectURL(url);
              }}
            >
              📊 Download Action Plan
            </Button>
          </Grid>
          <Grid item xs={12} md={4}>
            <Button
              variant="outlined"
              startIcon={<ScheduleIcon />}
              fullWidth
              onClick={() => {
                dispatch(addNotification({
                  type: 'info',
                  title: 'Calendar Integration',
                  message: 'Calendar integration feature coming soon!',
                }));
              }}
            >
              📅 Add to Calendar
            </Button>
          </Grid>
          <Grid item xs={12} md={4}>
            <Button
              variant="outlined"
              startIcon={<PsychologyIcon />}
              fullWidth
              onClick={() => {
                dispatch(addNotification({
                  type: 'info',
                  title: 'AI Analysis',
                  message: 'Refreshing AI analysis...',
                }));
                // Trigger refetch
                window.location.reload();
              }}
            >
              🔄 Refresh Analysis
            </Button>
          </Grid>
        </Grid>
      </Box>
    </Box>
  );
};
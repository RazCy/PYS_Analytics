import React, { useEffect } from 'react';
import { Box, Typography, Card, CardContent, Grid, CircularProgress, Alert, Chip, Button } from '@mui/material';
import { useQuery } from 'react-query';
import { useDispatch } from 'react-redux';
import { apiService } from '@/services/api';
import { setLoading, addNotification } from '@/store/slices/uiSlice';

export const CustomerRecommendations: React.FC = () => {
  const dispatch = useDispatch();

  const { data, isLoading, error } = useQuery(
    'recommendations',
    () => apiService.getRecommendations(),
    {
      onSuccess: (data) => {
        console.log('📊 Recommendations data loaded from API:', data);
        dispatch(addNotification({
          type: 'success',
          title: 'Success',
          message: 'Recommendations data loaded successfully',
        }));
      },
      onError: (error) => {
        console.error('❌ Recommendations data load failed:', error);
        dispatch(addNotification({
          type: 'error',
          title: 'Error',
          message: 'Failed to load recommendations data',
        }));
      },
    }
  );

  useEffect(() => {
    dispatch(setLoading(isLoading));
  }, [isLoading, dispatch]);

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
        <CircularProgress />
        <Typography variant="h6" sx={{ ml: 2 }}>
          Loading recommendations...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error">
          Failed to load recommendations data. Please check your API connection.
        </Alert>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Error: {error instanceof Error ? error.message : 'Unknown error occurred'}
        </Typography>
      </Box>
    );
  }

  const recommendationsData = data?.data || {
    personalizedRecommendations: [],
    upsellingOpportunities: [],
    crossSellingSuggestions: [],
    retentionStrategies: [],
    engagementInsights: []
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        🔮 Customer Recommendations
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        AI-powered customer recommendations and insights
      </Typography>

      {/* Data Source Indicator */}
      <Typography variant="body2" color="success.main" sx={{ mb: 2 }}>
        ✅ Data loaded from API - {data ? 'Live data' : 'Default values'}
      </Typography>

      <Grid container spacing={3}>
        {/* Personalized Recommendations */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Personalized Service Recommendations
              </Typography>
              {recommendationsData.personalizedRecommendations && recommendationsData.personalizedRecommendations.length > 0 ? (
                <Grid container spacing={2}>
                  {recommendationsData.personalizedRecommendations.map((rec: any, index: number) => (
                    <Grid item xs={12} sm={6} md={4} key={index}>
                      <Box sx={{ p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                        <Typography variant="subtitle1" gutterBottom>
                          {rec.customerName}
                        </Typography>
                        <Chip 
                          label={rec.priority} 
                          color={getPriorityColor(rec.priority)}
                          size="small"
                          sx={{ mb: 1 }}
                        />
                        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                          {rec.recommendation}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Confidence: {rec.confidence}%
                        </Typography>
                        <Button size="small" variant="outlined" sx={{ mt: 1 }}>
                          Apply
                        </Button>
                      </Box>
                    </Grid>
                  ))}
                </Grid>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No personalized recommendations available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Upselling Opportunities */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Upselling Opportunities
              </Typography>
              {recommendationsData.upsellingOpportunities && recommendationsData.upsellingOpportunities.length > 0 ? (
                <Box>
                  {recommendationsData.upsellingOpportunities.map((opportunity: any, index: number) => (
                    <Box key={index} sx={{ mb: 2, p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        {opportunity.service}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {opportunity.description}
                      </Typography>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                        <Typography variant="body2" color="text.secondary">
                          Potential Revenue: ${opportunity.potentialRevenue}
                        </Typography>
                        <Chip 
                          label={opportunity.priority} 
                          color={getPriorityColor(opportunity.priority)}
                          size="small"
                        />
                      </Box>
                    </Box>
                  ))}
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No upselling opportunities available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Cross-selling Suggestions */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Cross-selling Suggestions
              </Typography>
              {recommendationsData.crossSellingSuggestions && recommendationsData.crossSellingSuggestions.length > 0 ? (
                <Box>
                  {recommendationsData.crossSellingSuggestions.map((suggestion: any, index: number) => (
                    <Box key={index} sx={{ mb: 2, p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        {suggestion.product}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {suggestion.reason}
                      </Typography>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                        <Typography variant="body2" color="text.secondary">
                          Success Rate: {suggestion.successRate}%
                        </Typography>
                        <Chip 
                          label={suggestion.category} 
                          color="info"
                          size="small"
                        />
                      </Box>
                    </Box>
                  ))}
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No cross-selling suggestions available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Retention Strategies */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Retention Strategies
              </Typography>
              {recommendationsData.retentionStrategies && recommendationsData.retentionStrategies.length > 0 ? (
                <Box>
                  {recommendationsData.retentionStrategies.map((strategy: any, index: number) => (
                    <Box key={index} sx={{ mb: 2, p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        {strategy.strategy}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {strategy.description}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                        Expected Impact: {strategy.impact}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No retention strategies available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Engagement Insights */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Customer Engagement Insights
              </Typography>
              {recommendationsData.engagementInsights && recommendationsData.engagementInsights.length > 0 ? (
                <Box>
                  {recommendationsData.engagementInsights.map((insight: any, index: number) => (
                    <Box key={index} sx={{ mb: 2, p: 2, border: 1, borderColor: 'divider', borderRadius: 1 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        {insight.insight}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {insight.description}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                        Action Required: {insight.actionRequired}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No engagement insights available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

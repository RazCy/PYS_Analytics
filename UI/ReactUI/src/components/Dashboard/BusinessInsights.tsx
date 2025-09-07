import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
} from '@mui/material';
import {
  TrendingUp,
  TrendingDown,
  Warning,
  CheckCircle,
  Info,
} from '@mui/icons-material';

interface BusinessInsightsProps {
  data: any;
}

export const BusinessInsights: React.FC<BusinessInsightsProps> = ({ data }) => {
  const insights = [
    {
      type: 'success',
      icon: <CheckCircle />,
      title: 'Revenue Growth',
      description: `Revenue increased by ${data.monthlyGrowth || 0}% this month`,
      priority: 'high',
    },
    {
      type: 'warning',
      icon: <Warning />,
      title: 'Average Booking Value',
      description: 'Consider upselling strategies to increase average booking value',
      priority: 'medium',
    },
    {
      type: 'info',
      icon: <TrendingUp />,
      title: 'Customer Engagement',
      description: 'Customer engagement is trending upward',
      priority: 'low',
    },
    {
      type: 'warning',
      icon: <TrendingDown />,
      title: 'Conversion Rate',
      description: 'Conversion rate could be improved with better targeting',
      priority: 'medium',
    },
  ];

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'error';
      case 'medium':
        return 'warning';
      case 'low':
        return 'info';
      default:
        return 'default';
    }
  };

  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Typography variant="h6" component="h3" gutterBottom>
          Business Insights
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          AI-powered insights and recommendations
        </Typography>

        <List>
          {insights.map((insight, index) => (
            <ListItem key={index} sx={{ px: 0, py: 1 }}>
              <ListItemIcon sx={{ minWidth: 40 }}>
                <Box
                  sx={{
                    color: insight.type === 'success' ? 'success.main' : 
                           insight.type === 'warning' ? 'warning.main' : 'info.main',
                  }}
                >
                  {insight.icon}
                </Box>
              </ListItemIcon>
              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Typography variant="subtitle2">
                      {insight.title}
                    </Typography>
                    <Chip
                      label={insight.priority}
                      size="small"
                      color={getPriorityColor(insight.priority) as any}
                    />
                  </Box>
                }
                secondary={
                  <Typography variant="body2" color="text.secondary">
                    {insight.description}
                  </Typography>
                }
              />
            </ListItem>
          ))}
        </List>
      </CardContent>
    </Card>
  );
};

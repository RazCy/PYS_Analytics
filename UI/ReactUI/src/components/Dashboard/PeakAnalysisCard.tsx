import React from 'react';
import { Card, CardContent, Typography, Box, useTheme, alpha } from '@mui/material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

interface PeakAnalysisCardProps {
  data: Array<{ 
    hour?: string; 
    day?: string; 
    name?: string; 
    season?: string;
    bookings: number; 
    value?: number;
  }>;
  title: string;
  subtitle?: string;
  xAxisKey: 'hour' | 'day' | 'name' | 'season';
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'error' | 'info';
  showLegend?: boolean;
}

export const PeakAnalysisCard: React.FC<PeakAnalysisCardProps> = ({ 
  data, 
  title, 
  subtitle = "Peak analysis with dynamic coloring",
  xAxisKey,
  color = 'primary',
  showLegend = true
}) => {
  const theme = useTheme();

  const getColorValue = (colorName: string) => {
    switch (colorName) {
      case 'primary': return theme.palette.primary.main;
      case 'secondary': return theme.palette.secondary.main;
      case 'success': return theme.palette.success.main;
      case 'warning': return theme.palette.warning.main;
      case 'error': return theme.palette.error.main;
      case 'info': return theme.palette.info.main;
      default: return theme.palette.primary.main;
    }
  };

  const cardColor = getColorValue(color);

  // Calculate peak analysis
  const maxBookings = Math.max(...data.map(item => item.bookings));
  const minBookings = Math.min(...data.map(item => item.bookings));
  const range = maxBookings - minBookings;

  // Dynamic color function based on booking intensity
  const getBarColor = (bookings: number) => {
    if (range === 0) return cardColor;
    
    const intensity = (bookings - minBookings) / range;
    
    if (theme.palette.mode === 'dark') {
      // Dark mode colors - darker for peak, lighter for off-peak
      if (intensity >= 0.8) return alpha(cardColor, 0.9); // Peak hours - very bright
      if (intensity >= 0.6) return alpha(cardColor, 0.7); // High activity
      if (intensity >= 0.4) return alpha(cardColor, 0.5); // Medium activity
      if (intensity >= 0.2) return alpha(cardColor, 0.3); // Low activity
      return alpha(cardColor, 0.2); // Very low activity
    } else {
      // Light mode colors - darker for peak, lighter for off-peak
      if (intensity >= 0.8) return cardColor; // Peak hours - full color
      if (intensity >= 0.6) return alpha(cardColor, 0.8); // High activity
      if (intensity >= 0.4) return alpha(cardColor, 0.6); // Medium activity
      if (intensity >= 0.2) return alpha(cardColor, 0.4); // Low activity
      return alpha(cardColor, 0.3); // Very low activity
    }
  };

  const getIntensityLabel = (bookings: number) => {
    const intensity = range === 0 ? 0 : (bookings - minBookings) / range;
    
    if (intensity >= 0.8) return 'Peak Hours';
    if (intensity >= 0.6) return 'High Activity';
    if (intensity >= 0.4) return 'Medium Activity';
    if (intensity >= 0.2) return 'Low Activity';
    return 'Very Low Activity';
  };

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <Box
          sx={{
            backgroundColor: theme.palette.background.paper,
            border: `1px solid ${theme.palette.divider}`,
            borderRadius: 2,
            p: 2,
            boxShadow: theme.shadows[8],
          }}
        >
          <Typography variant="body2" sx={{ fontWeight: 600, mb: 1 }}>
            {label}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>
            Bookings: {data.bookings}
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Box 
              sx={{ 
                width: 8, 
                height: 8, 
                borderRadius: '50%', 
                backgroundColor: getBarColor(data.bookings) 
              }} 
            />
            <Typography variant="caption" color="text.secondary">
              {getIntensityLabel(data.bookings)}
            </Typography>
          </Box>
        </Box>
      );
    }
    return null;
  };

  return (
    <Card
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        background: theme.palette.mode === 'dark' 
          ? `linear-gradient(135deg, ${alpha(cardColor, 0.05)} 0%, ${alpha(cardColor, 0.02)} 100%)`
          : `linear-gradient(135deg, ${alpha(cardColor, 0.02)} 0%, ${alpha(cardColor, 0.01)} 100%)`,
        border: `1px solid ${alpha(cardColor, 0.1)}`,
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        '&:hover': {
          transform: 'translateY(-2px)',
          boxShadow: theme.palette.mode === 'dark'
            ? `0 10px 15px -3px ${alpha(cardColor, 0.2)}, 0 4px 6px -2px ${alpha(cardColor, 0.1)}`
            : `0 10px 15px -3px ${alpha(cardColor, 0.1)}, 0 4px 6px -2px ${alpha(cardColor, 0.05)}`,
        },
      }}
    >
      <CardContent sx={{ flexGrow: 1, p: 3 }}>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" component="h3" gutterBottom sx={{ fontWeight: 600 }}>
            {title}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {subtitle}
          </Typography>
        </Box>
        
        <Box sx={{ height: 300 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={theme.palette.divider} opacity={0.3} />
              <XAxis 
                dataKey={xAxisKey} 
                tick={{ fontSize: 12, fill: theme.palette.text.secondary }}
                axisLine={{ stroke: theme.palette.divider }}
                tickLine={{ stroke: theme.palette.divider }}
              />
              <YAxis 
                tick={{ fontSize: 12, fill: theme.palette.text.secondary }}
                axisLine={{ stroke: theme.palette.divider }}
                tickLine={{ stroke: theme.palette.divider }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="bookings" radius={[4, 4, 0, 0]}>
                {data.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={getBarColor(entry.bookings)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Box>

        {/* Legend */}
        {showLegend && (
          <Box sx={{ mt: 2, display: 'flex', flexWrap: 'wrap', gap: 2, justifyContent: 'center' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Box 
                sx={{ 
                  width: 12, 
                  height: 12, 
                  borderRadius: '50%', 
                  backgroundColor: getBarColor(maxBookings) 
                }} 
              />
              <Typography variant="caption" color="text.secondary">
                Peak Hours
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Box 
                sx={{ 
                  width: 12, 
                  height: 12, 
                  borderRadius: '50%', 
                  backgroundColor: getBarColor((maxBookings + minBookings) / 2) 
                }} 
              />
              <Typography variant="caption" color="text.secondary">
                Medium Activity
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Box 
                sx={{ 
                  width: 12, 
                  height: 12, 
                  borderRadius: '50%', 
                  backgroundColor: getBarColor(minBookings) 
                }} 
              />
              <Typography variant="caption" color="text.secondary">
                Low Activity
              </Typography>
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

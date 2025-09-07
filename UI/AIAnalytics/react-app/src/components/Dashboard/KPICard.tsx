import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  useTheme,
  alpha,
  useMediaQuery,
} from '@mui/material';
import { TrendingUp, TrendingDown } from '@mui/icons-material';

interface KPICardProps {
  title: string;
  value: number;
  change: number;
  format: 'number' | 'currency' | 'percentage';
  icon: string;
  color?: 'primary' | 'secondary' | 'success' | 'warning' | 'error' | 'info';
}

export const KPICard: React.FC<KPICardProps> = ({
  title,
  value,
  change,
  format,
  icon,
  color = 'primary',
}) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isPositive = change >= 0;

  const formatValue = (val: number, fmt: string) => {
    switch (fmt) {
      case 'currency':
        return new Intl.NumberFormat('en-IN', {
          style: 'currency',
          currency: 'INR',
        }).format(val);
      case 'percentage':
        return `${val.toFixed(1)}%`;
      case 'number':
      default:
        return new Intl.NumberFormat('en-US').format(val);
    }
  };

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

  return (
    <Card
      sx={{
        height: '100%',
        position: 'relative',
        overflow: 'hidden',
        background: theme.palette.mode === 'dark' 
          ? `linear-gradient(135deg, ${alpha(cardColor, 0.1)} 0%, ${alpha(cardColor, 0.05)} 100%)`
          : `linear-gradient(135deg, ${alpha(cardColor, 0.05)} 0%, ${alpha(cardColor, 0.02)} 100%)`,
        border: `1px solid ${alpha(cardColor, 0.2)}`,
        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: theme.palette.mode === 'dark'
            ? `0 20px 25px -5px ${alpha(cardColor, 0.3)}, 0 10px 10px -5px ${alpha(cardColor, 0.2)}`
            : `0 20px 25px -5px ${alpha(cardColor, 0.2)}, 0 10px 10px -5px ${alpha(cardColor, 0.1)}`,
        },
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '4px',
          background: `linear-gradient(90deg, ${cardColor} 0%, ${alpha(cardColor, 0.7)} 100%)`,
        },
      }}
    >
      <CardContent sx={{ p: { xs: 2, sm: 3 } }}>
        <Box sx={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          mb: { xs: 2, sm: 3 },
          flexDirection: { xs: 'column', sm: 'row' },
          alignItems: { xs: 'flex-start', sm: 'center' }
        }}>
          <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
            <Box
              sx={{
                width: { xs: 40, sm: 48 },
                height: { xs: 40, sm: 48 },
                borderRadius: 2,
                backgroundColor: alpha(cardColor, 0.1),
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                mr: 2,
              }}
            >
              <Typography variant={isMobile ? "h6" : "h5"} sx={{ color: cardColor }}>
                {icon}
              </Typography>
            </Box>
            <Typography 
              variant="body2" 
              color="text.secondary" 
              sx={{ 
                fontWeight: 500,
                fontSize: { xs: '0.75rem', sm: '0.875rem' },
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
                flex: 1,
                minWidth: 0,
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap'
              }}
            >
              {title}
            </Typography>
          </Box>
        </Box>

        <Typography
          variant={isMobile ? "h4" : "h3"}
          component="div"
          sx={{
            fontWeight: 700,
            color: theme.palette.text.primary,
            mb: { xs: 1.5, sm: 2 },
            fontSize: { xs: '1.5rem', sm: '2rem' },
            lineHeight: 1.2,
            wordBreak: 'break-word',
          }}
        >
          {formatValue(value, format)}
        </Typography>

        <Box sx={{ 
          display: 'flex', 
          justifyContent: 'space-between',
          flexDirection: { xs: 'column', sm: 'row' },
          alignItems: { xs: 'flex-start', sm: 'center' },
          gap: { xs: 1, sm: 0 }
        }}>
          <Box sx={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap' }}>
            <Chip
              icon={isPositive ? <TrendingUp sx={{ fontSize: { xs: '0.875rem', sm: '1rem' } }} /> : <TrendingDown sx={{ fontSize: { xs: '0.875rem', sm: '1rem' } }} />}
              label={`${isPositive ? '+' : ''}${change.toFixed(1)}%`}
              color={isPositive ? 'success' : 'error'}
              size="small"
              sx={{ 
                mr: 1,
                fontWeight: 600,
                fontSize: { xs: '0.7rem', sm: '0.75rem' },
                height: { xs: 20, sm: 24 },
              }}
            />
            <Typography 
              variant="caption" 
              color="text.secondary" 
              sx={{ 
                fontWeight: 500,
                fontSize: { xs: '0.7rem', sm: '0.75rem' }
              }}
            >
              vs last month
            </Typography>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};

import React from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Box,
  Typography,
  Divider,
  Chip,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import {
  Dashboard as DashboardIcon,
  Upload as UploadIcon,
  Timeline as PatternsIcon,
  Analytics as AnalysisIcon,
  Psychology as RecommendationsIcon,
  AutoAwesome as EnhancedIcon,
} from '@mui/icons-material';
import { RootState } from '@/store/store';
import { toggleSidebar, setCurrentPage } from '@/store/slices/uiSlice';

const navigationItems = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    icon: <DashboardIcon />,
    path: '/dashboard',
  },
  {
    id: 'upload',
    label: 'Upload Data',
    icon: <UploadIcon />,
    path: '/upload',
  },
  {
    id: 'patterns',
    label: 'Booking Patterns',
    icon: <PatternsIcon />,
    path: '/patterns',
  },
  {
    id: 'analysis',
    label: 'Customer Analysis',
    icon: <AnalysisIcon />,
    path: '/analysis',
  },
  {
    id: 'recommendations',
    label: 'Customer Recommendations',
    icon: <RecommendationsIcon />,
    path: '/recommendations',
  },
  {
    id: 'enhanced-recommendations',
    label: 'Enhanced Recommendations',
    icon: <EnhancedIcon />,
    path: '/enhanced-recommendations',
  },
];

const drawerWidth = 280;

export const Sidebar: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  
  const { sidebarOpen } = useSelector((state: RootState) => state.ui);

  const handleNavigation = (path: string, id: string) => {
    console.log('Navigating to:', path, 'with id:', id);
    navigate(path);
    dispatch(setCurrentPage(id));
    if (isMobile) {
      dispatch(toggleSidebar());
    }
  };

  const drawerContent = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <Box sx={{ p: 3, pb: 2 }}>
        {/* Logo */}
        <Box sx={{ 
          display: 'flex', 
          justifyContent: 'center', 
          mb: 2,
          width: '100%',
          height: '80px',
        }}>
          <img 
            src="/pys_logo.png" 
            alt="Pick Your Slot Logo" 
            style={{ 
              width: '80px', 
              height: '80px',
              objectFit: 'contain',
              display: 'block'
            }} 
          />
        </Box>
        
        <Typography variant="h5" component="h1" sx={{ fontWeight: 700, color: theme.palette.primary.main, textAlign: 'center' }}>
          PICK YOUR SLOT
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5, textAlign: 'center' }}>
          Transform your booking data into actionable insights
        </Typography>
      </Box>

      <Divider />

      {/* Navigation */}
      <List sx={{ flexGrow: 1, px: 1, py: 2 }}>
        {navigationItems.map((item) => {
          const isActive = location.pathname === item.path;
          return (
            <ListItem key={item.id} disablePadding sx={{ mb: 0.5 }}>
              <ListItemButton
                onClick={() => handleNavigation(item.path, item.id)}
                sx={{
                  borderRadius: 2,
                  backgroundColor: isActive ? theme.palette.primary.main : 'transparent',
                  color: isActive ? theme.palette.primary.contrastText : theme.palette.text.primary,
                  '&:hover': {
                    backgroundColor: isActive 
                      ? theme.palette.primary.dark 
                      : theme.palette.action.hover,
                  },
                  transition: 'all 0.2s ease-in-out',
                }}
              >
                <ListItemIcon
                  sx={{
                    color: isActive ? theme.palette.primary.contrastText : theme.palette.text.secondary,
                    minWidth: 40,
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText
                  primary={item.label}
                  primaryTypographyProps={{
                    fontWeight: isActive ? 600 : 400,
                    fontSize: '0.9rem',
                  }}
                />
                {isActive && (
                  <Chip
                    label="Active"
                    size="small"
                    sx={{
                      backgroundColor: theme.palette.primary.contrastText,
                      color: theme.palette.primary.main,
                      fontSize: '0.7rem',
                      height: 20,
                    }}
                  />
                )}
              </ListItemButton>
            </ListItem>
          );
        })}
      </List>

      <Divider />

      {/* Footer */}
      <Box sx={{ p: 2 }}>
        <Typography variant="caption" color="text.secondary" align="center" display="block">
          AI Analytics Dashboard v1.0
        </Typography>
      </Box>
    </Box>
  );

  return (
    <Drawer
      variant={isMobile ? 'temporary' : 'permanent'}
      open={sidebarOpen}
      onClose={() => dispatch(toggleSidebar())}
      sx={{
        width: drawerWidth,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: drawerWidth,
          boxSizing: 'border-box',
          backgroundColor: theme.palette.background.paper,
          borderRight: `1px solid ${theme.palette.divider}`,
        },
      }}
    >
      {drawerContent}
    </Drawer>
  );
};

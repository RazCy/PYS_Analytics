import React, { useEffect, useState } from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Box,
  Badge,
  Avatar,
  Menu,
  MenuItem,
  Chip,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Notifications as NotificationsIcon,
  AccountCircle,
  Settings,
  Logout,
  Brightness4,
  Brightness7,
} from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { useQuery } from 'react-query';
import { RootState } from '@/store/store';
import { toggleSidebar, setTheme } from '@/store/slices/uiSlice';
import { apiService } from '@/services/api';

export const Header: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const dispatch = useDispatch();
  
  const { theme: currentTheme, notifications } = useSelector((state: RootState) => state.ui);
  const { user } = useSelector((state: RootState) => state.auth);

  const [anchorEl, setAnchorEl] = React.useState<null | HTMLElement>(null);
  const [vendorName, setVendorName] = useState<string>('');
  const [userName, setUserName] = useState<string>('');

  // Fetch current user data from API
  const { data: currentUserData, isLoading: isCurrentUserLoading } = useQuery(
    'currentUser',
    () => apiService.getCurrentUser(),
    {
      onSuccess: (data) => {
        console.log('👤 Current user data loaded from API');
        const userData = data?.data || data;
        
        if (userData) {
          // Store user and vendor info in session storage and state
          if (userData.vendorName) {
            sessionStorage.setItem('vendorId', userData.vendorId?.toString() || '');
            sessionStorage.setItem('vendorName', userData.vendorName);
            setVendorName(userData.vendorName);
            console.log('💾 Vendor loaded:', userData.vendorName);
          }
          
          if (userData.name) {
            sessionStorage.setItem('userName', userData.name);
            setUserName(userData.name);
            console.log('👤 User loaded:', userData.name);
          }
        } else {
          console.log('❌ No user data found in API response');
        }
      },
      onError: (error) => {
        console.error('❌ Current user data load failed:', error);
      },
    }
  );

  // Check for existing user and vendor data in session storage on mount
  useEffect(() => {
    const storedVendorName = sessionStorage.getItem('vendorName');
    const storedUserName = sessionStorage.getItem('userName');
    
    if (storedVendorName) {
      setVendorName(storedVendorName);
    }
    if (storedUserName) {
      setUserName(storedUserName);
    }
  }, []);

  const handleMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleThemeToggle = () => {
    dispatch(setTheme(currentTheme === 'light' ? 'dark' : 'light'));
  };

  const unreadNotifications = notifications.filter(n => !n.read).length;

  return (
    <AppBar
      position="static"
      elevation={0}
      sx={{
        backgroundColor: theme.palette.background.paper,
        borderBottom: `1px solid ${theme.palette.divider}`,
        color: theme.palette.text.primary,
        backdropFilter: 'blur(8px)',
        background: theme.palette.mode === 'dark' 
          ? `linear-gradient(135deg, ${theme.palette.background.paper} 0%, ${theme.palette.background.default} 100%)`
          : `linear-gradient(135deg, ${theme.palette.background.paper} 0%, ${theme.palette.grey[50]} 100%)`,
      }}
    >
      <Toolbar sx={{ px: { xs: 2, md: 3 }, py: 1 }}>
        {/* Mobile Menu Button */}
        {isMobile && (
          <IconButton
            edge="start"
            color="inherit"
            aria-label="menu"
            onClick={() => dispatch(toggleSidebar())}
            sx={{ 
              mr: 2,
              backgroundColor: theme.palette.action.hover,
              '&:hover': {
                backgroundColor: theme.palette.action.selected,
              },
            }}
          >
            <MenuIcon />
          </IconButton>
        )}

        {/* Page Title */}
        <Box sx={{ flexGrow: 1, minWidth: 0 }}>
          <Typography 
            variant={isMobile ? "h6" : "h5"} 
            component="div" 
            sx={{ 
              fontWeight: 700, 
              color: theme.palette.text.primary,
              fontSize: { xs: '1.1rem', sm: '1.5rem' },
              lineHeight: 1.2,
              overflow: 'hidden',
              textOverflow: 'ellipsis',
              whiteSpace: { xs: 'nowrap', sm: 'normal' }
            }}
          >
            {vendorName ? `${vendorName} AI Analytics Dashboard` : 'AI Analytics Dashboard'}
          </Typography>
          <Typography 
            variant="body2" 
            color="text.secondary" 
            sx={{ 
              mt: 0.5,
              display: { xs: 'none', sm: 'block' },
              fontSize: { xs: '0.75rem', sm: '0.875rem' }
            }}
          >
            Real-time insights and analytics
          </Typography>
        </Box>

        {/* Right Side Actions */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: { xs: 0.5, sm: 1 } }}>
          {/* Theme Toggle */}
          <IconButton 
            onClick={handleThemeToggle} 
            color="inherit"
            size={isMobile ? "small" : "medium"}
            sx={{
              backgroundColor: theme.palette.action.hover,
              '&:hover': {
                backgroundColor: theme.palette.action.selected,
              },
            }}
          >
            {currentTheme === 'light' ? <Brightness4 /> : <Brightness7 />}
          </IconButton>

          {/* Notifications */}
          <IconButton 
            color="inherit"
            size={isMobile ? "small" : "medium"}
            sx={{
              backgroundColor: theme.palette.action.hover,
              '&:hover': {
                backgroundColor: theme.palette.action.selected,
              },
            }}
          >
            <Badge badgeContent={unreadNotifications} color="error">
              <NotificationsIcon />
            </Badge>
          </IconButton>

          {/* User Welcome - Hidden on mobile */}
          {userName && !isMobile && (
            <Typography variant="body2" color="text.secondary" sx={{ mr: 2, fontWeight: 500 }}>
              Welcome, {userName}
            </Typography>
          )}

          {/* API Status - Hidden on mobile */}
          {!isMobile && (
            <Chip
              label="API Connected"
              color="success"
              size="small"
              sx={{ mr: 1, fontWeight: 600, fontSize: '0.75rem' }}
            />
          )}

          {/* User Menu */}
          <IconButton
            size={isMobile ? "medium" : "large"}
            aria-label="account of current user"
            aria-controls="menu-appbar"
            aria-haspopup="true"
            onClick={handleMenuOpen}
            color="inherit"
            sx={{
              backgroundColor: theme.palette.action.hover,
              '&:hover': {
                backgroundColor: theme.palette.action.selected,
              },
            }}
          >
            <Avatar sx={{ 
              width: { xs: 32, sm: 36 }, 
              height: { xs: 32, sm: 36 }, 
              bgcolor: theme.palette.primary.main, 
              fontWeight: 600,
              fontSize: { xs: '0.875rem', sm: '1rem' }
            }}>
              {userName?.charAt(0) || user?.name?.charAt(0) || 'U'}
            </Avatar>
          </IconButton>

          <Menu
            id="menu-appbar"
            anchorEl={anchorEl}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'right',
            }}
            keepMounted
            transformOrigin={{
              vertical: 'top',
              horizontal: 'right',
            }}
            open={Boolean(anchorEl)}
            onClose={handleMenuClose}
            PaperProps={{
              sx: {
                mt: 1,
                minWidth: 200,
                borderRadius: 2,
                boxShadow: theme.shadows[8],
                border: `1px solid ${theme.palette.divider}`,
              },
            }}
          >
            <MenuItem onClick={handleMenuClose} sx={{ py: 1.5 }}>
              <AccountCircle sx={{ mr: 2, color: theme.palette.text.secondary }} />
              Profile
            </MenuItem>
            <MenuItem onClick={handleMenuClose} sx={{ py: 1.5 }}>
              <Settings sx={{ mr: 2, color: theme.palette.text.secondary }} />
              Settings
            </MenuItem>
            <MenuItem onClick={handleMenuClose} sx={{ py: 1.5 }}>
              <Logout sx={{ mr: 2, color: theme.palette.text.secondary }} />
              Logout
            </MenuItem>
          </Menu>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

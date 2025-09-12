import React from 'react';
import { Box, useTheme, useMediaQuery } from '@mui/material';
import { useQuery } from 'react-query';
import { useDispatch } from 'react-redux';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { NotificationSnackbar } from '../Notification/NotificationSnackbar';
import { LoadingOverlay } from '../Loading/LoadingOverlay';
import { apiService } from '@/services/api';
import { setUser } from '@/store/slices/authSlice';
import { User } from '@/types';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const dispatch = useDispatch();

  // Fetch current user data from API at the top level
  const { data: currentUserData, isLoading: isCurrentUserLoading } = useQuery(
    'currentUser',
    () => apiService.getCurrentUser(),
    {
      onSuccess: (data) => {
        const userData = data?.data || data;
        
        if (userData) {
          // Create user object with roles
          const user: User = {
            id: userData.id || userData.userId || '',
            name: userData.name || '',
            email: userData.email || '',
            roles: userData.roles || [],
            vendorId: userData.vendorId?.toString() || '',
            vendorName: userData.vendorName || '',
          };
          
          // Store user in Redux
          dispatch(setUser(user));
          
          // Store user and vendor info in session storage
          if (userData.vendorName) {
            sessionStorage.setItem('vendorId', userData.vendorId?.toString() || '');
            sessionStorage.setItem('vendorName', userData.vendorName);
          }
          
          if (userData.name) {
            sessionStorage.setItem('userName', userData.name);
          }
        }
      },
      onError: (error) => {
        console.error('❌ Current user data load failed:', error);
      },
    }
  );

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar */}
      <Sidebar />
      
      {/* Main Content Area */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          display: 'flex',
          flexDirection: 'column',
          minHeight: '100vh',
          backgroundColor: theme.palette.background.default,
          width: { xs: '100%', md: 'calc(100% - 280px)' },
        }}
      >
        {/* Header */}
        <Header />
        
        {/* Page Content */}
        <Box
          sx={{
            flexGrow: 1,
            padding: { xs: theme.spacing(2), sm: theme.spacing(3) },
            paddingTop: { xs: theme.spacing(1), sm: theme.spacing(2) },
            paddingBottom: { xs: theme.spacing(2), sm: theme.spacing(2) },
            overflow: 'auto',
            maxWidth: '100%',
          }}
        >
          {children}
        </Box>
      </Box>

      {/* Global Components */}
      <NotificationSnackbar />
      <LoadingOverlay />
    </Box>
  );
};

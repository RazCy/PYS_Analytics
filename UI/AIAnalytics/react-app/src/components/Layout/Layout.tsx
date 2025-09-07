import React from 'react';
import { Box, useTheme, useMediaQuery } from '@mui/material';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { NotificationSnackbar } from '../Notification/NotificationSnackbar';
import { LoadingOverlay } from '../Loading/LoadingOverlay';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));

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

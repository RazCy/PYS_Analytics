import React from 'react';
import { Backdrop, CircularProgress, Box, Typography } from '@mui/material';
import { useSelector } from 'react-redux';
import { RootState } from '@/store/store';

export const LoadingOverlay: React.FC = () => {
  const { loading } = useSelector((state: RootState) => state.ui);

  return (
    <Backdrop
      sx={{
        color: '#fff',
        zIndex: (theme) => theme.zIndex.drawer + 1,
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
      }}
      open={loading}
    >
      <Box
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 2,
        }}
      >
        <CircularProgress color="inherit" size={60} />
        <Typography variant="h6" color="inherit">
          Loading...
        </Typography>
      </Box>
    </Backdrop>
  );
};

import React from 'react';
import { Snackbar, Alert, AlertTitle, IconButton } from '@mui/material';
import { Close as CloseIcon } from '@mui/icons-material';
import { useSelector, useDispatch } from 'react-redux';
import { RootState } from '@/store/store';
import { removeNotification } from '@/store/slices/uiSlice';

export const NotificationSnackbar: React.FC = () => {
  const dispatch = useDispatch();
  const { notifications } = useSelector((state: RootState) => state.ui);

  const handleClose = (notificationId: string) => {
    dispatch(removeNotification(notificationId));
  };

  const latestNotification = notifications[notifications.length - 1];

  if (!latestNotification) {
    return null;
  }

  return (
    <Snackbar
      open={true}
      autoHideDuration={6000}
      onClose={() => handleClose(latestNotification.id)}
      anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
    >
      <Alert
        severity={latestNotification.type}
        onClose={() => handleClose(latestNotification.id)}
        action={
          <IconButton
            size="small"
            aria-label="close"
            color="inherit"
            onClick={() => handleClose(latestNotification.id)}
          >
            <CloseIcon fontSize="small" />
          </IconButton>
        }
        sx={{ width: '100%' }}
      >
        <AlertTitle>{latestNotification.title}</AlertTitle>
        {latestNotification.message}
      </Alert>
    </Snackbar>
  );
};

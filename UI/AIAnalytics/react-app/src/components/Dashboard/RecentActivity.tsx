import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Avatar,
  Chip,
  Box,
  Divider,
} from '@mui/material';
import { Person, AttachMoney, Schedule } from '@mui/icons-material';
import { Booking } from '@/types';

interface RecentActivityProps {
  bookings: Booking[];
}

const getStatusColor = (status: string) => {
  switch (status.toLowerCase()) {
    case 'completed':
      return 'success';
    case 'pending':
      return 'warning';
    case 'cancelled':
      return 'error';
    default:
      return 'default';
  }
};

export const RecentActivity: React.FC<RecentActivityProps> = ({ bookings }) => {
  const recentBookings = bookings.slice(0, 5);

  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Typography variant="h6" component="h3" gutterBottom>
          Recent Bookings
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Latest customer bookings and activities
        </Typography>

        <List>
          {recentBookings.length > 0 ? (
            recentBookings.map((booking, index) => (
              <React.Fragment key={booking.id}>
                <ListItem sx={{ px: 0 }}>
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: 'primary.main' }}>
                      <Person />
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText
                    primary={
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Typography variant="subtitle2">
                          {booking.customerName}
                        </Typography>
                        <Chip
                          label={booking.status}
                          size="small"
                          color={getStatusColor(booking.status) as any}
                        />
                      </Box>
                    }
                    secondary={
                      <Box>
                        <Typography variant="body2" color="text.secondary">
                          {booking.service}
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5 }}>
                          <AttachMoney fontSize="small" color="action" />
                          <Typography variant="body2" color="text.secondary">
                            ₹{booking.amount.toLocaleString()}
                          </Typography>
                          <Schedule fontSize="small" color="action" />
                          <Typography variant="body2" color="text.secondary">
                            {new Date(booking.date).toLocaleDateString()}
                          </Typography>
                        </Box>
                      </Box>
                    }
                  />
                </ListItem>
                {index < recentBookings.length - 1 && <Divider />}
              </React.Fragment>
            ))
          ) : (
            <ListItem>
              <ListItemText
                primary="No recent bookings"
                secondary="Bookings will appear here as they come in"
              />
            </ListItem>
          )}
        </List>
      </CardContent>
    </Card>
  );
};

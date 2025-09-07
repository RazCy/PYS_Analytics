import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  Grid,
  Box,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
} from '@mui/material';
import { DataGrid, GridColDef } from '@mui/x-data-grid';

interface UploadedFile {
  file: File;
  preview: string;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
  data?: any;
  error?: string;
}

interface DataSummaryProps {
  files: UploadedFile[];
}

export const DataSummary: React.FC<DataSummaryProps> = ({ files }) => {
  const totalRows = files.reduce((sum, file) => sum + (file.data?.rows || 0), 0);
  const totalFiles = files.length;
  const totalSize = files.reduce((sum, file) => sum + file.file.size, 0);

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  // Sample data for preview (in real app, this would come from the uploaded data)
  const sampleData = [
    { id: 1, customerName: 'John Doe', service: 'Gym Session', amount: 50, date: '2024-01-15', status: 'Completed' },
    { id: 2, customerName: 'Jane Smith', service: 'Spa Treatment', amount: 120, date: '2024-01-14', status: 'Pending' },
    { id: 3, customerName: 'Mike Johnson', service: 'Badminton', amount: 25, date: '2024-01-13', status: 'Completed' },
  ];

  const columns: GridColDef[] = [
    { field: 'customerName', headerName: 'Customer Name', width: 150 },
    { field: 'service', headerName: 'Service', width: 150 },
    { field: 'amount', headerName: 'Amount', width: 100, type: 'number' },
    { field: 'date', headerName: 'Date', width: 120 },
    { field: 'status', headerName: 'Status', width: 120 },
  ];

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Data Summary
      </Typography>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h4" color="primary">
                {totalFiles}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Files Uploaded
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h4" color="success.main">
                {totalRows.toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Total Rows
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h4" color="info.main">
                {formatFileSize(totalSize)}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Total Size
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography variant="h4" color="warning.main">
                {Math.round(totalRows / totalFiles).toLocaleString()}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Avg Rows/File
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* File Details Table */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Uploaded Files
          </Typography>
          <TableContainer component={Paper} variant="outlined">
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>File Name</TableCell>
                  <TableCell>Size</TableCell>
                  <TableCell>Rows</TableCell>
                  <TableCell>Status</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {files.map((file, index) => (
                  <TableRow key={index}>
                    <TableCell>{file.file.name}</TableCell>
                    <TableCell>{formatFileSize(file.file.size)}</TableCell>
                    <TableCell>{file.data?.rows || 0}</TableCell>
                    <TableCell>
                      <Chip
                        label={file.status}
                        color={file.status === 'success' ? 'success' : 'default'}
                        size="small"
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      {/* Data Preview */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Data Preview
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            First few rows of your uploaded data
          </Typography>
          <Box sx={{ height: 400, width: '100%' }}>
            <DataGrid
              rows={sampleData}
              columns={columns}
              initialState={{
                pagination: {
                  paginationModel: { page: 0, pageSize: 5 },
                },
              }}
              pageSizeOptions={[5, 10, 25]}
              disableRowSelectionOnClick
              sx={{
                border: 'none',
                '& .MuiDataGrid-cell': {
                  borderBottom: '1px solid #f0f0f0',
                },
              }}
            />
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
};

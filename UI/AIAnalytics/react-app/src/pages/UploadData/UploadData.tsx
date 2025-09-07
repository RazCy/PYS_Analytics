import React, { useState, useCallback } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  Grid,
  Paper,
} from '@mui/material';
import { useDropzone } from 'react-dropzone';
import { useMutation } from 'react-query';
import { useDispatch } from 'react-redux';
import { Upload, CloudUpload } from '@mui/icons-material';
import { apiService } from '@/services/api';
import { addNotification } from '@/store/slices/uiSlice';
import { FilePreview } from '@/components/Upload/FilePreview';
import { DataSummary } from '@/components/Upload/DataSummary';

interface UploadedFile {
  file: File;
  preview: string;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
  data?: any;
  error?: string;
}

export const UploadData: React.FC = () => {
  const dispatch = useDispatch();
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);


  const uploadMutation = useMutation(
    (file: File) => apiService.uploadCsv(file),
    {
      onSuccess: (data, file) => {
        // Handle API response - extract data from ApiResponse structure
        const rawData = data?.data || data;
        console.log('🔍 DEBUG: Upload success - Raw API data:', rawData);
        console.log('🔍 DEBUG: Upload success - Data type:', typeof rawData);
        
        // Extract rows count from the response
        const rowsProcessed = rawData?.rows_processed || rawData?.rows || rawData?.total_rows || rawData?.total_bookings || 0;
        console.log('🔍 DEBUG: Upload success - Rows processed:', rowsProcessed);
        
        setUploadedFiles(prev => 
          prev.map(f => 
            f.file === file 
              ? { ...f, status: 'success', data: { rows: rowsProcessed, ...rawData }, progress: 100 }
              : f
          )
        );
        dispatch(addNotification({
          type: 'success',
          title: 'Upload Successful',
          message: `File uploaded successfully! ${rowsProcessed} rows processed.`,
        }));
      },
      onError: (error: any, file) => {
        setUploadedFiles(prev => 
          prev.map(f => 
            f.file === file 
              ? { ...f, status: 'error', error: error.message, progress: 0 }
              : f
          )
        );
        dispatch(addNotification({
          type: 'error',
          title: 'Upload Failed',
          message: error.message || 'Failed to upload file',
        }));
      },
    }
  );

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: UploadedFile[] = acceptedFiles.map(file => ({
      file,
      preview: URL.createObjectURL(file),
      status: 'pending',
      progress: 0,
    }));
    setUploadedFiles(prev => [...prev, ...newFiles]);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    },
    multiple: true,
  });

  const handleUpload = (file: File) => {
    setUploadedFiles(prev => 
      prev.map(f => 
        f.file === file 
          ? { ...f, status: 'uploading', progress: 50 }
          : f
      )
    );
    uploadMutation.mutate(file);
  };

  const handleRemove = (file: File) => {
    setUploadedFiles(prev => prev.filter(f => f.file !== file));
  };


  const pendingFiles = uploadedFiles.filter(f => f.status === 'pending');
  const uploadingFiles = uploadedFiles.filter(f => f.status === 'uploading');
  const successFiles = uploadedFiles.filter(f => f.status === 'success');
  const errorFiles = uploadedFiles.filter(f => f.status === 'error');

  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          📁 Upload Data
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
          Upload your booking data CSV file to begin analysis
        </Typography>
        <Typography variant="body2" color="info.main" sx={{ 
          p: 2, 
          backgroundColor: 'info.50', 
          borderRadius: 1,
          border: '1px solid',
          borderColor: 'info.200'
        }}>
          ℹ️ <strong>Note:</strong> Make sure your Python backend API is running and accepts the JWT token in the <code>X-Auth-Token</code> header.
        </Typography>

      </Box>

      {/* Upload Area */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Paper
            {...getRootProps()}
            sx={{
              p: 4,
              textAlign: 'center',
              border: '2px dashed',
              borderColor: isDragActive ? 'primary.main' : 'grey.300',
              backgroundColor: isDragActive ? 'primary.50' : 'grey.50',
              cursor: 'pointer',
              transition: 'all 0.2s ease-in-out',
              '&:hover': {
                borderColor: 'primary.main',
                backgroundColor: 'primary.50',
              },
            }}
          >
            <input {...getInputProps()} />
            <CloudUpload sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              {isDragActive ? 'Drop the files here...' : 'Drag & drop files here, or click to select'}
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Supports CSV, XLS, and XLSX files
            </Typography>
            <Button variant="contained" startIcon={<Upload />}>
              Choose Files
            </Button>
          </Paper>
        </CardContent>
      </Card>

      {/* File Status */}
      {uploadedFiles.length > 0 && (
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="primary">
                  {pendingFiles.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Pending
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="warning.main">
                  {uploadingFiles.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Uploading
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="success.main">
                  {successFiles.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Success
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="error.main">
                  {errorFiles.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Errors
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* File List */}
      {uploadedFiles.map((uploadedFile, index) => (
        <FilePreview
          key={index}
          file={uploadedFile}
          onUpload={() => handleUpload(uploadedFile.file)}
          onRemove={() => handleRemove(uploadedFile.file)}
        />
      ))}

      {/* Data Summary */}
      {successFiles.length > 0 && (
        <DataSummary files={successFiles} />
      )}
    </Box>
  );
};

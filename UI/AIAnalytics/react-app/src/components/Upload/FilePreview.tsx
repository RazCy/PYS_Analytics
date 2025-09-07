import React from 'react';
import {
  Card,
  CardContent,
  Box,
  Typography,
  Button,
  LinearProgress,
  Chip,
  IconButton,
  Alert,
} from '@mui/material';
import {
  Upload,
  Delete,
  CheckCircle,
  Error,
  Description,
} from '@mui/icons-material';

interface UploadedFile {
  file: File;
  preview: string;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
  data?: any;
  error?: string;
}

interface FilePreviewProps {
  file: UploadedFile;
  onUpload: () => void;
  onRemove: () => void;
}

export const FilePreview: React.FC<FilePreviewProps> = ({
  file,
  onUpload,
  onRemove,
}) => {
  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getStatusIcon = () => {
    switch (file.status) {
      case 'success':
        return <CheckCircle color="success" />;
      case 'error':
        return <Error color="error" />;
      case 'uploading':
        return <LinearProgress variant="determinate" value={file.progress} />;
      default:
        return <Description color="action" />;
    }
  };

  const getStatusColor = () => {
    switch (file.status) {
      case 'success':
        return 'success';
      case 'error':
        return 'error';
      case 'uploading':
        return 'warning';
      default:
        return 'default';
    }
  };

  return (
    <Card sx={{ mb: 2 }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          {/* File Icon */}
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            {getStatusIcon()}
          </Box>

          {/* File Info */}
          <Box sx={{ flexGrow: 1 }}>
            <Typography variant="subtitle1" gutterBottom>
              {file.file.name}
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
              <Typography variant="body2" color="text.secondary">
                {formatFileSize(file.file.size)}
              </Typography>
              <Chip
                label={file.status}
                color={getStatusColor() as any}
                size="small"
              />
              {file.data && (
                <Chip
                  label={`${file.data.rows || 0} rows`}
                  color="info"
                  size="small"
                />
              )}
            </Box>

            {/* Progress Bar for Uploading */}
            {file.status === 'uploading' && (
              <LinearProgress
                variant="determinate"
                value={file.progress}
                sx={{ mb: 1 }}
              />
            )}

            {/* Error Message */}
            {file.status === 'error' && file.error && (
              <Alert severity="error" sx={{ mt: 1 }}>
                {file.error}
              </Alert>
            )}

            {/* Success Message */}
            {file.status === 'success' && file.data && (
              <Alert severity="success" sx={{ mt: 1 }}>
                File processed successfully! {file.data.rows} rows loaded.
              </Alert>
            )}
          </Box>

          {/* Actions */}
          <Box sx={{ display: 'flex', gap: 1 }}>
            {file.status === 'pending' && (
              <Button
                variant="contained"
                startIcon={<Upload />}
                onClick={onUpload}
                size="small"
              >
                Upload
              </Button>
            )}
            <IconButton
              color="error"
              onClick={onRemove}
              size="small"
            >
              <Delete />
            </IconButton>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};

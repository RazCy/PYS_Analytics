import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Box } from '@mui/material';
import { Layout } from './components/Layout/Layout';
import { ProtectedRoute } from './components/Auth/ProtectedRoute';
import { ErrorBoundary } from './components/ErrorBoundary/ErrorBoundary';

// Pages
import { Dashboard } from './pages/Dashboard/Dashboard';
import { UploadData } from './pages/UploadData/UploadData';
import { BookingPatterns } from './pages/BookingPatterns/BookingPatterns';
import { CustomerAnalysis } from './pages/CustomerAnalysis/CustomerAnalysis';
import { CustomerRecommendations } from './pages/CustomerRecommendations/CustomerRecommendations';
import { EnhancedRecommendations } from './pages/EnhancedRecommendations/EnhancedRecommendations';
import { NotFound } from './pages/NotFound/NotFound';

function App() {
  return (
    <ErrorBoundary>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/upload"
            element={
              <ProtectedRoute>
                <UploadData />
              </ProtectedRoute>
            }
          />
          <Route
            path="/patterns"
            element={
              <ProtectedRoute>
                <BookingPatterns />
              </ProtectedRoute>
            }
          />
          <Route
            path="/analysis"
            element={
              <ProtectedRoute>
                <CustomerAnalysis />
              </ProtectedRoute>
            }
          />
          <Route
            path="/recommendations"
            element={
              <ProtectedRoute>
                <CustomerRecommendations />
              </ProtectedRoute>
            }
          />
          <Route
            path="/enhanced-recommendations"
            element={
              <ProtectedRoute>
                <EnhancedRecommendations />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Layout>
    </ErrorBoundary>
  );
}

export default App;

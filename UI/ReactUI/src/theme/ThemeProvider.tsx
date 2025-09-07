import React from 'react';
import { createTheme, ThemeProvider as MuiThemeProvider, alpha } from '@mui/material/styles';
import { useSelector } from 'react-redux';
import { RootState } from '@/store/store';

interface ThemeProviderProps {
  children: React.ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ children }) => {
  const { theme: themeMode } = useSelector((state: RootState) => state.ui);

  const theme = createTheme({
    palette: {
      mode: themeMode,
      primary: {
        main: themeMode === 'dark' ? '#6366f1' : '#3b82f6',
        light: themeMode === 'dark' ? '#818cf8' : '#60a5fa',
        dark: themeMode === 'dark' ? '#4f46e5' : '#2563eb',
        contrastText: '#ffffff',
      },
      secondary: {
        main: themeMode === 'dark' ? '#8b5cf6' : '#7c3aed',
        light: themeMode === 'dark' ? '#a78bfa' : '#8b5cf6',
        dark: themeMode === 'dark' ? '#7c3aed' : '#6d28d9',
        contrastText: '#ffffff',
      },
      success: {
        main: '#10b981',
        light: '#34d399',
        dark: '#059669',
      },
      warning: {
        main: '#f59e0b',
        light: '#fbbf24',
        dark: '#d97706',
      },
      error: {
        main: '#ef4444',
        light: '#f87171',
        dark: '#dc2626',
      },
      info: {
        main: themeMode === 'dark' ? '#06b6d4' : '#0891b2',
        light: themeMode === 'dark' ? '#22d3ee' : '#22d3ee',
        dark: themeMode === 'dark' ? '#0891b2' : '#0e7490',
      },
      divider: themeMode === 'dark' ? '#374151' : '#e5e7eb',
      background: {
        default: themeMode === 'dark' ? '#0f172a' : '#f8fafc',
        paper: themeMode === 'dark' ? '#1e2432' : '#ffffff',
      },
      text: {
        primary: themeMode === 'dark' ? '#ffffff' : '#212121',
        secondary: themeMode === 'dark' ? '#f0f0f0' : '#757575',
        disabled: themeMode === 'dark' ? '#c0c0c0' : '#9e9e9e',
      },
    },
    typography: {
      fontFamily: '"Poppins", "Inter", "Roboto", "Helvetica", "Arial", sans-serif',
      h1: {
        fontSize: '2.5rem',
        fontWeight: 700,
        lineHeight: 1.2,
        letterSpacing: '-0.025em',
      },
      h2: {
        fontSize: '2rem',
        fontWeight: 700,
        lineHeight: 1.3,
        letterSpacing: '-0.025em',
      },
      h3: {
        fontSize: '1.75rem',
        fontWeight: 600,
        lineHeight: 1.4,
        letterSpacing: '-0.025em',
      },
      h4: {
        fontSize: '1.5rem',
        fontWeight: 600,
        lineHeight: 1.4,
        letterSpacing: '-0.025em',
      },
      h5: {
        fontSize: '1.25rem',
        fontWeight: 600,
        lineHeight: 1.5,
        letterSpacing: '-0.025em',
      },
      h6: {
        fontSize: '1rem',
        fontWeight: 600,
        lineHeight: 1.6,
        letterSpacing: '-0.025em',
      },
      body1: {
        fontSize: '1rem',
        lineHeight: 1.6,
        fontWeight: 400,
      },
      body2: {
        fontSize: '0.875rem',
        lineHeight: 1.5,
        fontWeight: 400,
      },
      button: {
        textTransform: 'none',
        fontWeight: 500,
        letterSpacing: '0.025em',
      },
      caption: {
        fontSize: '0.75rem',
        lineHeight: 1.4,
        fontWeight: 500,
        letterSpacing: '0.025em',
      },
    },
    shape: {
      borderRadius: 12,
    },
    spacing: 8,
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            textTransform: 'none',
            fontWeight: 500,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          contained: {
            backgroundColor: themeMode === 'dark' ? '#667eea' : undefined,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&:hover': {
              backgroundColor: themeMode === 'dark' ? '#5a6fd8' : undefined,
            },
          },
          outlined: {
            borderColor: themeMode === 'dark' ? '#667eea' : undefined,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&:hover': {
              backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
              borderColor: themeMode === 'dark' ? '#5a6fd8' : undefined,
            },
          },
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 16,
            boxShadow: themeMode === 'dark' 
              ? '0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2)' 
              : '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
            backgroundColor: themeMode === 'dark' ? '#1e293b' : '#ffffff',
            border: themeMode === 'dark' ? '1px solid #374151' : '1px solid #e5e7eb',
            transition: 'all 0.2s ease-in-out',
            '&:hover': {
              boxShadow: themeMode === 'dark' 
                ? '0 10px 15px -3px rgba(0, 0, 0, 0.4), 0 4px 6px -2px rgba(0, 0, 0, 0.3)' 
                : '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
            },
          },
        },
      },
      MuiAppBar: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#1e293b' : '#ffffff',
            color: themeMode === 'dark' ? '#f1f5f9' : '#0f172a',
          },
        },
      },
      MuiDrawer: {
        styleOverrides: {
          paper: {
            backgroundColor: themeMode === 'dark' ? '#1e293b' : '#ffffff',
            borderRight: themeMode === 'dark' ? '1px solid #374151' : '1px solid #e5e7eb',
          },
        },
      },
      MuiChip: {
        styleOverrides: {
          root: {
            borderRadius: 6,
            backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&.MuiChip-colorPrimary': {
              backgroundColor: themeMode === 'dark' ? '#667eea' : undefined,
              color: themeMode === 'dark' ? '#ffffff' : undefined,
            },
            '&.MuiChip-colorSuccess': {
              backgroundColor: themeMode === 'dark' ? '#4caf50' : undefined,
              color: themeMode === 'dark' ? '#ffffff' : undefined,
            },
            '&.MuiChip-colorWarning': {
              backgroundColor: themeMode === 'dark' ? '#ff9800' : undefined,
              color: themeMode === 'dark' ? '#ffffff' : undefined,
            },
            '&.MuiChip-colorError': {
              backgroundColor: themeMode === 'dark' ? '#f44336' : undefined,
              color: themeMode === 'dark' ? '#ffffff' : undefined,
            },
          },
        },
      },
      MuiAlert: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            backgroundColor: themeMode === 'dark' ? '#1e2432' : undefined,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#1e2432' : '#ffffff',
          },
        },
      },
      MuiTableContainer: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#1e2432' : '#ffffff',
          },
        },
      },
      MuiTableCell: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            borderBottom: themeMode === 'dark' ? '1px solid #2a2f4a' : undefined,
          },
          head: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            fontWeight: 600,
          },
        },
      },
      MuiTableHead: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
          },
        },
      },
      MuiTableRow: {
        styleOverrides: {
          root: {
            '&:hover': {
              backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            },
          },
        },
      },
      MuiIconButton: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&:hover': {
              backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            },
          },
        },
      },
      MuiTypography: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h1: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h2: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h3: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h4: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h5: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          h6: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
          body1: {
            color: themeMode === 'dark' ? '#f0f0f0' : undefined,
          },
          body2: {
            color: themeMode === 'dark' ? '#e0e0e0' : undefined,
          },
        },
      },
      MuiLinearProgress: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
          },
          bar: {
            backgroundColor: themeMode === 'dark' ? '#667eea' : undefined,
          },
        },
      },
      MuiCircularProgress: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#667eea' : undefined,
          },
        },
      },
      MuiAccordion: {
        styleOverrides: {
          root: {
            backgroundColor: themeMode === 'dark' ? '#1e2432' : undefined,
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&:before': {
              backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            },
          },
        },
      },
      MuiAccordionSummary: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
            '&:hover': {
              backgroundColor: themeMode === 'dark' ? '#2a2f4a' : undefined,
            },
          },
        },
      },
      MuiAccordionDetails: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#f0f0f0' : undefined,
          },
        },
      },
      MuiStepper: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
        },
      },
      MuiStepLabel: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#ffffff' : undefined,
          },
        },
      },
      MuiStepContent: {
        styleOverrides: {
          root: {
            color: themeMode === 'dark' ? '#f0f0f0' : undefined,
          },
        },
      },
    },
  });

  return <MuiThemeProvider theme={theme}>{children}</MuiThemeProvider>;
};

"""
App Pages module for AI Analytics Dashboard
Centralizes all page imports for easy access
"""

# Import all page modules
from . import upload
from . import dashboard
from . import patterns
from . import rfm
from . import predictions
from . import churn
from . import recommendations

# Define available pages for easy reference
AVAILABLE_PAGES = [
    'upload',
    'dashboard', 
    'patterns',
    'rfm',
    'predictions',
    'churn',
    'recommendations'
]

# Export everything for easy imports
__all__ = [
    'upload',
    'dashboard',
    'patterns', 
    'rfm',
    'predictions',
    'churn',
    'recommendations',
    'AVAILABLE_PAGES'
]

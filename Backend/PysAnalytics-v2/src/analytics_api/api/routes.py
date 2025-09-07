"""
API routes for the Analytics API.
"""

from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import pandas as pd
import os
from typing import Dict, Any

from ..core.exceptions import (
    ValidationError, 
    DataProcessingError, 
    FileUploadError,
    AIServiceError
)
from ..core.logging import logger
from ..core.auth import require_auth, optional_auth, get_current_user_id
from ..services.data_analyzer import DataAnalyzer
from ..services.ml_service import MLService
from ..services.ai_service import AIService
from ..models.booking import (
    BookingUploadResponse,
    PredictionRequest,
    AIAnalysisRequest,
    RecommendationRequest
)

# Create Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize services
data_analyzer = DataAnalyzer()
ml_service = MLService()
ai_service = AIService()

# Global data storage (in production, use a proper database)
current_data: pd.DataFrame = None


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'Analytics API is running',
        'version': '2.0.0'
    })


@api_bp.route('/auth/validate', methods=['POST'])
def validate_token():
    """Validate JWT token and return customer information."""
    try:
        from ..core.auth import auth_middleware
        
        # Get token from request
        token = auth_middleware.get_token_from_request()
        if not token:
            return jsonify({
                'error': 'Token required',
                'message': 'JWT token not provided'
            }), 400
        
        # Validate token
        customer_info = auth_middleware.validate_token(token)
        
        return jsonify({
            'valid': True,
            'user_id': customer_info['user_id'],
            'username': customer_info['username'],
            'user_email': customer_info['user_email'],
            'token_info': customer_info['token_info']
        })
        
    except ValidationError as e:
        return jsonify({
            'valid': False,
            'error': 'Token validation failed',
            'message': str(e)
        }), 401
    except AIServiceError as e:
        return jsonify({
            'valid': False,
            'error': 'Authentication error',
            'message': str(e.message),
            'details': e.details
        }), 500
    except Exception as e:
        logger.error(f"Unexpected error in token validation: {str(e)}")
        return jsonify({
            'valid': False,
            'error': 'Internal error',
            'message': 'An unexpected error occurred'
        }), 500


@api_bp.route('/auth/user-info', methods=['GET'])
@require_auth
def get_user_info():
    """Get current authenticated user information."""
    try:
        user_info = get_current_user_id()
        if not user_info:
            return jsonify({'error': 'User information not available'}), 400
        
        from flask import g
        return jsonify({
            'user_id': g.user_info['userId'],
            'username': g.user_info['username'],
            'user_email': g.user_info['user_email'],
            'token_info': g.user_info['tokenId']
        })
        
    except Exception as e:
        logger.error(f"Error getting user info: {str(e)}")
        return jsonify({'error': 'Failed to get user information'}), 500


@api_bp.route('/upload', methods=['POST'])
@require_auth
def upload_data():
    """
    Upload and process booking data CSV file.
    
    Returns:
        JSON response with upload status and row count
    """
    try:
        if 'file' not in request.files:
            raise ValidationError("No file provided")
        
        file = request.files['file']
        if file.filename == '':
            raise ValidationError("No file selected")
        
        # Validate file extension
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', ['.csv', '.xlsx', '.xls'])
        if not any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
            raise ValidationError(f"File type not allowed. Allowed types: {allowed_extensions}")
        
        # Read file
        if file.filename.lower().endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        
        # Validate required columns
        required_columns = [
            'CustomerName', 'BookingStatus', 'Activity', 'BookingAmount',
            'PersonCount', 'PaymentMode', 'BookedForDate', 'BookingTimeStamp'
        ]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValidationError(f"Missing required columns: {missing_columns}")
        
        # Process data
        processed_df = data_analyzer.preprocess_data(df)
        global current_data
        current_data = processed_df
        
        # Train ML models
        training_result = ml_service.train_models(processed_df)
        
        logger.info(f"Successfully uploaded and processed {len(processed_df)} rows")
        
        return jsonify(BookingUploadResponse(
            success=True,
            rows_processed=len(processed_df),
            message="Data uploaded and processed successfully",
            errors=None
        ).dict())
        
    except ValidationError as e:
        logger.warning(f"Validation error in upload: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e),
            'errors': [str(e)]
        }), 400
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Upload failed',
            'errors': [str(e)]
        }), 500


@api_bp.route('/dashboard-data', methods=['GET'])
@require_auth
def get_dashboard_data():
    """Get dashboard summary data."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        summary = data_analyzer.generate_summary(current_data)
        return jsonify(summary.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Dashboard data retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve dashboard data'}), 500


@api_bp.route('/customer-patterns', methods=['GET'])
@require_auth
def get_customer_patterns():
    """Get customer booking patterns analysis."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        patterns = data_analyzer.analyze_booking_patterns(current_data)
        return jsonify(patterns.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Customer patterns analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to analyze customer patterns'}), 500


@api_bp.route('/rfm-analysis', methods=['GET'])
@require_auth
def get_rfm_analysis():
    """Get RFM customer segmentation analysis."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        rfm_customers = data_analyzer.perform_rfm_analysis(current_data)
        return jsonify([customer.dict() for customer in rfm_customers])
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"RFM analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to perform RFM analysis'}), 500


@api_bp.route('/predictions', methods=['POST'])
@require_auth
def get_predictions():
    """Get ML predictions for various scenarios."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        request_data = request.get_json()
        prediction_type = request_data.get('type', 'cancellation')
        
        # Get predictions based on type
        if prediction_type == 'cancellation':
            predictions = ml_service.predict_cancellations(current_data)
        elif prediction_type == 'repeat_booking':
            predictions = ml_service.predict_repeat_bookings(current_data)
        elif prediction_type == 'churn':
            predictions = ml_service.predict_churn_risk(current_data)
        elif prediction_type == 'payment_abandonment':
            predictions = ml_service.predict_payment_abandonment(current_data)
        elif prediction_type == 'explicit_cancellation':
            predictions = ml_service.predict_explicit_cancellations(current_data)
        else:
            raise ValidationError(f"Unknown prediction type: {prediction_type}")
        
        return jsonify({
            'predictions': [pred.dict() for pred in predictions],
            'prediction_type': prediction_type,
            'total_predictions': len(predictions)
        })
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        return jsonify({'error': 'Failed to generate predictions'}), 500


@api_bp.route('/recommendations', methods=['GET', 'POST'])
@require_auth
def get_recommendations():
    """Get AI-powered business recommendations with optional parameters."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Get parameters from request
        request_params = {}
        if request.method == 'POST':
            request_data = request.get_json() or {}
            request_params = {
                'focus_areas': request_data.get('focus_areas'),
                'priority_levels': request_data.get('priority_levels'),
                'time_horizon': request_data.get('time_horizon'),
                'customer_segments': request_data.get('customer_segments'),
                'min_impact_threshold': request_data.get('min_impact_threshold'),
                'include_ai_insights': request_data.get('include_ai_insights', True),
                'include_ml_predictions': request_data.get('include_ml_predictions', True),
                'custom_filters': request_data.get('custom_filters')
            }
            # Remove None values
            request_params = {k: v for k, v in request_params.items() if v is not None}
        
        recommendations = ml_service.generate_recommendations(current_data, request_params)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Recommendations generation failed: {str(e)}")
        return jsonify({'error': 'Failed to generate recommendations'}), 500


@api_bp.route('/recommendations/advanced', methods=['POST'])
@require_auth
def get_advanced_recommendations():
    """Get advanced AI-powered business recommendations with full parameter validation."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Validate request data using Pydantic model
        try:
            request_data = request.get_json() or {}
            recommendation_request = RecommendationRequest(**request_data)
        except Exception as e:
            return jsonify({
                'error': 'Invalid request parameters',
                'message': str(e),
                'valid_parameters': {
                    'recommendation_type': 'comprehensive|patterns|revenue|customer_behavior',
                    'focus_areas': ['cancellation', 'revenue', 'customer_retention', 'operational'],
                    'priority_levels': ['critical', 'high_priority', 'opportunities', 'operational', 'strategic'],
                    'time_horizon': 'short_term|medium_term|long_term',
                    'customer_segments': ['high_value', 'at_risk', 'new_customers', 'repeat_customers'],
                    'min_impact_threshold': '0.0-1.0',
                    'include_ai_insights': 'true|false',
                    'include_ml_predictions': 'true|false',
                    'custom_filters': {
                        'date_range': {'start_date': 'YYYY-MM-DD', 'end_date': 'YYYY-MM-DD'},
                        'activity_types': ['Activity1', 'Activity2'],
                        'customer_segments': ['high_value', 'at_risk']
                    }
                }
            }), 400
        
        # Convert Pydantic model to dict for ML service
        request_params = recommendation_request.dict()
        
        recommendations = ml_service.generate_recommendations(current_data, request_params)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Advanced recommendations generation failed: {str(e)}")
        return jsonify({'error': 'Failed to generate advanced recommendations'}), 500


@api_bp.route('/ai-analysis', methods=['POST'])
def get_ai_analysis():
    """Get AI-powered business analysis."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        request_data = request.get_json()
        analysis_type = request_data.get('analysis_type', 'comprehensive')
        
        analysis = ai_service.analyze_booking_data(current_data, analysis_type)
        return jsonify(analysis)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"AI analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to perform AI analysis'}), 500


@api_bp.route('/customer-recommendations', methods=['GET'])
def get_customer_recommendations():
    """Get AI-powered customer-specific recommendations."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        recommendations = ai_service.analyze_all_customers_for_recommendations(current_data)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"Customer recommendations failed: {str(e)}")
        return jsonify({'error': 'Failed to generate customer recommendations'}), 500


@api_bp.route('/reminder-recommendations', methods=['GET'])
def get_reminder_recommendations():
    """Get customers recommended for reminder campaigns."""
    try:
        if current_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Get churn predictions
        churn_predictions = ml_service.predict_churn_risk(current_data)
        
        # Filter high-risk customers
        high_risk_customers = [
            pred for pred in churn_predictions 
            if pred.probability >= 0.6
        ]
        
        return jsonify({
            'reminders': [pred.dict() for pred in high_risk_customers],
            'total_customers': len(churn_predictions),
            'high_risk_count': len(high_risk_customers)
        })
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Reminder recommendations failed: {str(e)}")
        return jsonify({'error': 'Failed to generate reminder recommendations'}), 500


@api_bp.errorhandler(ValidationError)
def handle_validation_error(e):
    """Handle validation errors."""
    return jsonify({
        'error': e.message,
        'details': e.details,
        'status_code': e.status_code
    }), e.status_code


@api_bp.errorhandler(DataProcessingError)
def handle_data_processing_error(e):
    """Handle data processing errors."""
    return jsonify({
        'error': e.message,
        'details': e.details,
        'status_code': e.status_code
    }), e.status_code


@api_bp.errorhandler(AIServiceError)
def handle_ai_service_error(e):
    """Handle AI service errors."""
    return jsonify({
        'error': e.message,
        'details': e.details,
        'status_code': e.status_code
    }), e.status_code

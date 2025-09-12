"""
API routes for the Analytics API.
"""

from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any

from ..core.exceptions import (
    ValidationError, 
    DataProcessingError, 
    FileUploadError,
    AIServiceError
)
from ..core.logging import logger
from ..core.auth import require_auth, optional_auth, get_current_user_id, handle_cors_options, require_session_auth, require_role
from ..core.validators import input_validator, security_validator, make_json_serializable
from ..core.rate_limiter import rate_limit, get_user_identifier
from ..core.error_handler import production_error_handler
from ..core.config import settings
from ..core.session_manager import session_manager
from ..services.data_analyzer import DataAnalyzer
from ..services.ml_service import MLService
from ..services.ai_service import AIService
from ..services.vendor_service import VendorService
from ..services.ask_service import AskService
from ..services.booking_data_service import BookingDataService
from ..models.booking import (
    BookingUploadResponse,
    PredictionRequest,
    AIAnalysisRequest,
    RecommendationRequest,
    RecentBooking,
    RecentBookingsResponse,
    VendorInfo,
    VendorResponse,
    AskRequest,
    AskResponse
)

# Create Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# CORS headers are handled by Flask-CORS in app.py and @handle_cors_options decorator

# Initialize services
data_analyzer = DataAnalyzer()
ml_service = MLService()
ai_service = AIService()
vendor_service = VendorService()
booking_data_service = BookingDataService()

# Lazy initialization for ask service to support testing mode
class AskServiceManager:
    """Manager for ask service to support testing mode changes."""
    
    def __init__(self):
        self._instance = None
        self._last_testing_mode = None
    
    def get_service(self):
        """Get ask service instance, recreating if testing mode changed."""
        current_testing_mode = settings.testing_mode
        
        if (self._instance is None or 
            self._last_testing_mode != current_testing_mode):
            self._instance = AskService()
            self._last_testing_mode = current_testing_mode
            logger.info(f"AskService recreated with testing_mode={current_testing_mode}")
        
        return self._instance

ask_service_manager = AskServiceManager()

def get_ask_service():
    """Get current ask service instance."""
    return ask_service_manager.get_service()

# Session-based data storage - each user has their own data


@api_bp.route('/health', methods=['GET', 'OPTIONS'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'Analytics API is running',
        'version': '2.0.0',
        'timestamp': datetime.now().isoformat()
    })


@api_bp.route('/health/detailed', methods=['GET', 'OPTIONS'])
@handle_cors_options
def detailed_health_check():
    """Detailed health check endpoint for production monitoring."""
    try:
        from ..core.health import health_checker
        
        # Run comprehensive health checks
        health_status = health_checker.run_all_checks()
        
        return jsonify({
            'status': health_status.status,
            'message': health_status.message,
            'overall_score': health_status.overall_score,
            'timestamp': health_status.timestamp.isoformat(),
            'checks': health_status.checks,
            'uptime': health_checker.get_uptime()
        })
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'message': 'Health check failed',
            'error': str(e),
            'timestamp': pd.Timestamp.now().isoformat()
        }), 500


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


@api_bp.route('/vendors', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_auth
def get_vendors():
    """Get vendor information for the authenticated user."""
    try:
        from flask import g
        
        # Get mobile number from the authenticated user context
        # The 'sub' field in JWT token contains the mobile number
        mobile_number = g.user_info.get('sub')
        if not mobile_number:
            return jsonify({
                'error': 'Mobile number not available',
                'message': 'Unable to retrieve mobile number from JWT token sub field',
                'available_fields': list(g.user_info.keys()),
                'user_info': g.user_info
            }), 400
        
        # Get vendors for this user using mobile number
        vendor_response = vendor_service.get_vendors_by_user_id(str(mobile_number))
        return jsonify(vendor_response.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"Vendor retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve vendor information'}), 500


@api_bp.route('/vendors/<vendor_id>', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_auth
def get_vendor_by_id(vendor_id):
    """Get specific vendor information by vendor ID."""
    try:
        vendor = vendor_service.get_vendor_by_id(vendor_id)
        
        if vendor is None:
            return jsonify({
                'error': 'Vendor not found',
                'message': f'No vendor found with ID: {vendor_id}'
            }), 404
        
        return jsonify(vendor.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"Vendor retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve vendor information'}), 500


@api_bp.route('/vendors/all', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_auth
def get_all_vendors():
    """Get all vendors from the database."""
    try:
        vendor_response = vendor_service.get_all_vendors()
        return jsonify(vendor_response.dict())
        
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"All vendors retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve all vendors'}), 500


@api_bp.route('/vendors/debug', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_auth
def debug_vendors():
    """Debug vendor tables for the authenticated user."""
    try:
        from flask import g
        
        # Get mobile number from the authenticated user context
        # The 'sub' field in JWT token contains the mobile number
        mobile_number = g.user_info.get('sub')
        if not mobile_number:
            return jsonify({
                'error': 'Mobile number not available',
                'message': 'Unable to retrieve mobile number from JWT token sub field',
                'available_fields': list(g.user_info.keys()),
                'user_info': g.user_info
            }), 400
        
        # Get debug information using mobile number
        debug_info = vendor_service.debug_vendor_tables(str(mobile_number))
        return jsonify(debug_info)
        
    except Exception as e:
        logger.error(f"Vendor debug failed: {str(e)}")
        return jsonify({'error': 'Failed to debug vendor information'}), 500


@api_bp.route('/upload', methods=['POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('upload', get_user_identifier)
@require_role(['ROLE_ADMIN'])
@require_session_auth
def upload_data():
    """
    Upload and process booking data CSV file for the current user session.
    
    Returns:
        JSON response with upload status and row count
    """
    try:
        # Validate file upload
        if 'file' not in request.files:
            raise ValidationError("No file provided")
        
        file = request.files['file']
        file_validation = input_validator.validate_file_upload(file)
        
        # Read file
        if file.filename.lower().endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        
        logger.info(f"Original data loaded: {len(df)} rows")
        
        # Clean DataFrame to handle common data issues
        cleaned_df = input_validator.clean_dataframe(df)
        logger.info(f"After cleaning: {len(cleaned_df)} rows")
        
        # Validate cleaned DataFrame
        data_validation = input_validator.validate_dataframe(cleaned_df)
        
        # Process cleaned data
        processed_df = data_analyzer.preprocess_data(cleaned_df)
        logger.info(f"After preprocessing: {len(processed_df)} rows")
        
        # Store data in user's session
        from flask import g
        from ..core.session_manager import session_manager
        
        # Count rows after processing
        processed_rows = len(processed_df)
        
        upload_info = {
            'filename': file.filename,
            'upload_time': datetime.now().isoformat(),
            'rows_count': processed_rows,
            'columns': list(processed_df.columns)
        }
        
        session_manager.update_session_data(g.session_id, processed_df, upload_info)
        
        # Train ML models for this user's data
        try:
            training_result = ml_service.train_models(processed_df)
            logger.info("Successfully trained all ML models")
        except Exception as e:
            logger.warning(f"ML model training failed: {str(e)}")
            training_result = None
        
        logger.info(f"Successfully uploaded and processed {processed_rows} rows for session {g.session_id}")
        
        # Prepare response with data cleaning info
        response_data = BookingUploadResponse(
            success=True,
            rows_processed=processed_rows,
            message="Data uploaded and processed successfully",
            errors=None
        ).dict()
        
        # Add data cleaning information
        response_data['data_cleaning'] = {
            'original_rows': len(df),
            'cleaned_rows': len(cleaned_df),
            'processed_rows': processed_rows,
            'validation_info': data_validation
        }
        
        return jsonify(response_data)
        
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


@api_bp.route('/dashboard-data', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_dashboard_data():
    """Get dashboard summary data for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please load data first using /api/load-database-data or /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        summary = data_analyzer.generate_summary(session_data)
        return jsonify(summary.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Dashboard data retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve dashboard data'}), 500


@api_bp.route('/recent-bookings', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_recent_bookings():
    """Get the latest 10 bookings for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please load data first using /api/load-database-data or /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Sort by booking timestamp (most recent first) and get top 10
        recent_data = session_data.sort_values('BookingTimeStamp', ascending=False).head(10)
        
        # Convert to RecentBooking objects
        recent_bookings = []
        for _, row in recent_data.iterrows():
            booking = RecentBooking(
                customer_name=row['CustomerName'],
                booking_status=row['BookingStatus'],
                activity=row['Activity'],
                booking_amount=float(row['BookingAmount']),
                person_count=int(row['PersonCount']),
                payment_mode=row['PaymentMode'],
                booked_for_date=row['BookedForDate'].strftime('%Y-%m-%d') if pd.notna(row['BookedForDate']) else None,
                booking_timestamp=row['BookingTimeStamp'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['BookingTimeStamp']) else None,
                lead_time_days=int(row['lead_time']) if pd.notna(row['lead_time']) else None,
                is_cancelled=bool(row['is_cancelled'])
            )
            recent_bookings.append(booking)
        
        # Create response
        response = RecentBookingsResponse(
            recent_bookings=recent_bookings,
            total_count=len(recent_bookings),
            total_bookings=len(session_data),
            message=f"Retrieved {len(recent_bookings)} most recent bookings"
        )
        
        return jsonify(response.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Recent bookings retrieval failed: {str(e)}")
        return jsonify({'error': 'Failed to retrieve recent bookings'}), 500


@api_bp.route('/customer-patterns', methods=['GET', 'OPTIONS'])
@handle_cors_options
@require_session_auth
def get_customer_patterns():
    """Get customer booking patterns analysis for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        patterns = data_analyzer.analyze_booking_patterns(session_data)
        return jsonify(patterns.dict())
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Customer patterns analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to analyze customer patterns'}), 500


@api_bp.route('/rfm-analysis', methods=['GET', 'OPTIONS'])
@handle_cors_options
@require_session_auth
def get_rfm_analysis():
    """Get RFM customer segmentation analysis for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        rfm_customers = data_analyzer.perform_rfm_analysis(session_data)
        return jsonify([customer.dict() for customer in rfm_customers])
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"RFM analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to perform RFM analysis'}), 500


@api_bp.route('/predictions', methods=['POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('prediction', get_user_identifier)
@require_session_auth
def get_predictions():
    """Get ML predictions for various scenarios for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        request_data = request.get_json() or {}
        
        # Validate and sanitize input
        validated_data = input_validator.validate_json_payload(request_data)
        prediction_type = validated_data.get('type', 'cancellation')
        
        # Validate prediction type
        valid_types = ['cancellation', 'repeat_booking', 'churn', 'payment_abandonment', 'explicit_cancellation']
        if prediction_type not in valid_types:
            raise ValidationError(f"Invalid prediction type. Valid types: {valid_types}")
        
        # Get predictions based on type
        if prediction_type == 'cancellation':
            predictions = ml_service.predict_cancellations(session_data)
        elif prediction_type == 'repeat_booking':
            predictions = ml_service.predict_repeat_bookings(session_data)
        elif prediction_type == 'churn':
            predictions = ml_service.predict_churn_risk(session_data)
        elif prediction_type == 'payment_abandonment':
            predictions = ml_service.predict_payment_abandonment(session_data)
        elif prediction_type == 'explicit_cancellation':
            predictions = ml_service.predict_explicit_cancellations(session_data)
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


@api_bp.route('/recommendations', methods=['GET', 'POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('recommendation', get_user_identifier)
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_recommendations():
    """Get AI-powered business recommendations with optional parameters for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Get parameters from request
        request_params = {}
        if request.method == 'POST':
            request_data = request.get_json() or {}
            
            # Validate and sanitize input
            validated_data = input_validator.validate_json_payload(request_data)
            
            request_params = {
                'focus_areas': validated_data.get('focus_areas'),
                'priority_levels': validated_data.get('priority_levels'),
                'time_horizon': validated_data.get('time_horizon'),
                'customer_segments': validated_data.get('customer_segments'),
                'min_impact_threshold': validated_data.get('min_impact_threshold'),
                'include_ai_insights': validated_data.get('include_ai_insights', True),
                'include_ml_predictions': validated_data.get('include_ml_predictions', True),
                'custom_filters': validated_data.get('custom_filters')
            }
            # Remove None values
            request_params = {k: v for k, v in request_params.items() if v is not None}
        
        recommendations = ml_service.generate_recommendations(session_data, request_params)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Recommendations generation failed: {str(e)}")
        return jsonify({'error': 'Failed to generate recommendations'}), 500


@api_bp.route('/recommendations/advanced', methods=['POST', 'OPTIONS'])
@handle_cors_options
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_advanced_recommendations():
    """Get advanced AI-powered business recommendations with full parameter validation for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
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
        
        recommendations = ml_service.generate_recommendations(session_data, request_params)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Advanced recommendations generation failed: {str(e)}")
        return jsonify({'error': 'Failed to generate advanced recommendations'}), 500


@api_bp.route('/customers/comprehensive-analysis', methods=['GET', 'OPTIONS'])
@handle_cors_options
@require_session_auth
def get_comprehensive_customer_analysis():
    """Get comprehensive analysis for all distinct customers with all their records for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Get comprehensive analysis for all customers
        comprehensive_analyses = ml_service.analyze_all_customers_comprehensive(session_data)
        
        # Convert to dict format for JSON response
        analyses_data = []
        for analysis in comprehensive_analyses:
            analysis_dict = {
                'customer_analysis': analysis.customer_analysis.dict(),
                'predictions': {k: v.dict() for k, v in analysis.predictions.items()},
                'ai_insights': analysis.ai_insights,
                'recommendations': analysis.recommendations
            }
            analyses_data.append(analysis_dict)
        
        # Generate summary statistics
        total_customers = len(comprehensive_analyses)
        total_bookings = sum(analysis.customer_analysis.total_bookings for analysis in comprehensive_analyses)
        total_revenue = sum(analysis.customer_analysis.total_spent for analysis in comprehensive_analyses)
        
        # Customer segment distribution
        segment_distribution = {}
        for analysis in comprehensive_analyses:
            segment = analysis.customer_analysis.customer_segment
            segment_distribution[segment] = segment_distribution.get(segment, 0) + 1
        
        # Risk distribution
        high_risk_customers = len([a for a in comprehensive_analyses if a.customer_analysis.risk_score > 0.7])
        medium_risk_customers = len([a for a in comprehensive_analyses if 0.3 < a.customer_analysis.risk_score <= 0.7])
        low_risk_customers = len([a for a in comprehensive_analyses if a.customer_analysis.risk_score <= 0.3])
        
        summary = {
            'total_customers': total_customers,
            'total_bookings': total_bookings,
            'total_revenue': round(total_revenue, 2),
            'avg_bookings_per_customer': round(total_bookings / total_customers, 2) if total_customers > 0 else 0,
            'avg_revenue_per_customer': round(total_revenue / total_customers, 2) if total_customers > 0 else 0,
            'customer_segment_distribution': segment_distribution,
            'risk_distribution': {
                'high_risk': high_risk_customers,
                'medium_risk': medium_risk_customers,
                'low_risk': low_risk_customers
            },
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        return jsonify({
            'summary': summary,
            'customers': analyses_data,
            'total_analyzed': len(analyses_data)
        })
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Comprehensive customer analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to perform comprehensive customer analysis'}), 500


@api_bp.route('/ai-analysis', methods=['POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('ai_analysis', get_user_identifier)
@require_session_auth
def get_ai_analysis():
    """Get AI-powered business analysis for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        request_data = request.get_json() or {}
        
        # Validate and sanitize input
        validated_data = input_validator.validate_json_payload(request_data)
        analysis_type = validated_data.get('analysis_type', 'comprehensive')
        
        # Validate analysis type
        valid_types = ['comprehensive', 'patterns', 'revenue', 'customer_behavior']
        if analysis_type not in valid_types:
            raise ValidationError(f"Invalid analysis type. Valid types: {valid_types}")
        
        analysis = ai_service.analyze_booking_data(session_data, analysis_type)
        return jsonify(analysis)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"AI analysis failed: {str(e)}")
        return jsonify({'error': 'Failed to perform AI analysis'}), 500


@api_bp.route('/customer-recommendations', methods=['GET', 'OPTIONS'])
@handle_cors_options
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_customer_recommendations():
    """Get AI-powered customer-specific recommendations for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        recommendations = ai_service.analyze_all_customers_for_recommendations(session_data)
        return jsonify(recommendations)
        
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except AIServiceError as e:
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        logger.error(f"Customer recommendations failed: {str(e)}")
        return jsonify({'error': 'Failed to generate customer recommendations'}), 500


@api_bp.route('/reminder-recommendations', methods=['GET', 'OPTIONS'])
@handle_cors_options
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def get_reminder_recommendations():
    """Get customers recommended for reminder campaigns for the current user session."""
    try:
        from flask import g
        
        # Get data from user's session
        session_data = g.session_data
        if session_data is None:
            return jsonify({
                'error': 'No data available',
                'message': 'Please upload data first using /api/upload endpoint',
                'status': 'no_data'
            }), 404
        
        # Get churn predictions
        churn_predictions = ml_service.predict_churn_risk(session_data)
        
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


@api_bp.route('/ask', methods=['POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('ask', get_user_identifier)
@require_auth
def ask_question():
    """
    Ask a natural language question about booking data.
    
    This endpoint:
    1. Takes a natural language question and vendor_id
    2. Generates a SQL query using LLM
    3. Executes the query against the database
    4. Returns a natural language response based on the results
    """
    try:
        from flask import g
        
        # Validate request data
        request_data = request.get_json()
        if not request_data:
            return jsonify({'error': 'Request body is required'}), 400
        
        # Validate using Pydantic model
        ask_request = AskRequest(**request_data)
        
        # Process the question
        response = get_ask_service().process_question(ask_request)
        
        return jsonify(response.dict())
        
    except ValidationError as e:
        logger.warning(f"Validation error in ask endpoint: {str(e)}")
        return jsonify({'error': 'Invalid request data', 'details': str(e)}), 400
    except AIServiceError as e:
        logger.error(f"AI service error in ask endpoint: {str(e)}")
        return jsonify({'error': 'Unable to process your request at the moment.'}), 500
    except Exception as e:
        logger.error(f"Unexpected error in ask endpoint: {str(e)}")
        return jsonify({'error': 'Unable to process your request at the moment.'}), 500


@api_bp.route('/ask/health', methods=['GET', 'OPTIONS'])
@handle_cors_options
def ask_health_check():
    """Health check for the ask service."""
    try:
        health_status = get_ask_service().health_check()
        return jsonify(health_status)
    except Exception as e:
        logger.error(f"Ask health check failed: {str(e)}")
        return jsonify({
            'service': 'ask',
            'status': 'unhealthy',
            'error': str(e)
        }), 500


@api_bp.route('/ask/schema', methods=['GET', 'OPTIONS'])
@handle_cors_options
def get_ask_schema():
    """Get the BookingView table schema for the ask service."""
    try:
        schema = get_ask_service().get_table_schema()
        return jsonify(schema)
    except Exception as e:
        logger.error(f"Failed to get ask schema: {str(e)}")
        return jsonify({'error': 'Failed to retrieve schema information'}), 500


@api_bp.route('/ask/test', methods=['POST', 'OPTIONS'])
@handle_cors_options
def test_ask_with_sqlite():
    """
    Test endpoint for ask API with SQLite.
    This endpoint enables testing mode and uses SQLite database.
    """
    try:
        # Check if testing mode is enabled
        if not settings.testing_mode:
            return jsonify({
                'error': 'Testing mode not enabled',
                'message': 'Set TESTING_MODE=true environment variable to enable SQLite testing'
            }), 400
        
        # Handle OPTIONS request
        if request.method == 'OPTIONS':
            return '', 200
        
        # Validate request data
        if not request.is_json:
            return jsonify({'error': 'Content-Type must be application/json'}), 400
            
        request_data = request.get_json()
        if not request_data:
            return jsonify({'error': 'Request body is required'}), 400
        
        # Validate using Pydantic model
        ask_request = AskRequest(**request_data)
        
        # Process the question with testing mode
        response = get_ask_service().process_question(ask_request)
        
        return jsonify({
            'answer': response.answer,
            'testing_mode': True,
            'database_type': 'SQLite',
            'database_path': settings.sqlite_db_path
        })
        
    except ValidationError as e:
        logger.warning(f"Validation error in test ask endpoint: {str(e)}")
        return jsonify({'error': 'Invalid request data', 'details': str(e)}), 400
    except AIServiceError as e:
        logger.error(f"AI service error in test ask endpoint: {str(e)}")
        return jsonify({'error': 'Unable to process your request at the moment.'}), 500
    except Exception as e:
        logger.error(f"Unexpected error in test ask endpoint: {str(e)}")
        return jsonify({'error': 'Unable to process your request at the moment.'}), 500


@api_bp.route('/ask/config', methods=['GET', 'OPTIONS'])
@handle_cors_options
def get_ask_config():
    """Get ask API configuration information."""
    try:
        config_info = {
            'testing_mode': settings.testing_mode,
            'database_type': 'SQLite' if settings.testing_mode else 'MySQL',
            'sqlite_db_path': settings.sqlite_db_path if settings.testing_mode else None,
            'ai_available': get_ask_service().llm_service._is_ai_available(),
            'database_connected': get_ask_service().db_service.test_connection()
        }
        return jsonify(config_info)
    except Exception as e:
        logger.error(f"Failed to get ask config: {str(e)}")
        return jsonify({'error': 'Failed to retrieve configuration information'}), 500


@api_bp.route('/load-database-data', methods=['POST', 'OPTIONS'])
@handle_cors_options
@rate_limit('database', get_user_identifier)
@require_role(['ROLE_ADMIN', 'ROLE_VENDOR'])
@require_session_auth
def load_database_data():
    """
    Load booking data from database for the current user session.
    
    Request body:
        {
            "vendor_id": "optional_vendor_id"  // If not provided, loads all data
        }
    
    Returns:
        JSON response with load status and row count
    """
    try:
        from flask import g
        
        # Get request data
        request_data = request.get_json() or {}
        vendor_id = request_data.get('vendor_id')
        
        # Load data from database
        success = session_manager.load_data_from_database(g.session_id, vendor_id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Failed to load data from database',
                'error': 'No data found or database connection failed'
            }), 404
        
        # Get session data to return info
        session_data = session_manager.get_session(g.session_id)
        logger.info(f"session_data {session_data} details")
        if not session_data:
            return jsonify({
                'success': False,
                'message': 'Session not found'
            }), 404
        
        # Check if data exists and is not empty
        data = session_data.get('data')
        if data is None or (hasattr(data, 'empty') and data.empty):
            return jsonify({
                'success': False,
                'message': 'Data loaded but not available in session'
            }), 500
        
        # Get data info
        df = session_data['data']
        upload_info = session_data.get('upload_info', {})
        
        # Train ML models for this data
        try:
            training_result = ml_service.train_models(df)
            logger.info("Successfully trained all ML models for database data")
        except Exception as e:
            logger.warning(f"ML model training failed for database data: {str(e)}")
            training_result = None
        
        logger.info(f"Successfully loaded {len(df)} rows from database for session {g.session_id}")
        
        # Prepare response
        response_data = {
            'success': True,
            'rows_processed': len(df),
            'message': 'Data loaded from database successfully',
            'data_source': 'database',
            'vendor_id': vendor_id,
            'upload_info': upload_info
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Database data loading failed: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to load data from database',
            'error': str(e)
        }), 500


@api_bp.route('/database-info', methods=['GET', 'OPTIONS'])
@handle_cors_options
@rate_limit('analysis', get_user_identifier)
@require_auth
def get_database_info():
    """Get information about available data in the database."""
    try:
        # Get available vendors
        vendors = session_manager.get_available_vendors()
        
        # Get data summary
        summary = session_manager.get_data_summary()
        
        # Test database connection
        db_connected = booking_data_service.test_connection()
        
        return jsonify({
            'database_connected': db_connected,
            'available_vendors': vendors,
            'data_summary': summary,
            'testing_mode': settings.testing_mode,
            'database_type': 'SQLite' if settings.testing_mode else 'MySQL'
        })
        
    except Exception as e:
        logger.error(f"Failed to get database info: {str(e)}")
        return jsonify({'error': 'Failed to retrieve database information'}), 500


@api_bp.errorhandler(AIServiceError)
def handle_ai_service_error(e):
    """Handle AI service errors."""
    return jsonify({
        'error': e.message,
        'details': e.details,
        'status_code': e.status_code
    }), e.status_code

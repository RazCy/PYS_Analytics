"""
Booking data models and validation schemas.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator
import pandas as pd


class BookingData(BaseModel):
    """Schema for booking data validation."""
    
    customer_name: str = Field(..., description="Customer name")
    booking_status: str = Field(..., description="Booking status")
    activity: str = Field(..., description="Activity type")
    booking_amount: float = Field(..., ge=0, description="Booking amount")
    person_count: int = Field(..., ge=1, description="Number of persons")
    payment_mode: str = Field(..., description="Payment mode")
    booked_for_date: datetime = Field(..., description="Date for which booking is made")
    booking_timestamp: datetime = Field(..., description="When booking was made")
    
    @validator('booking_status')
    def validate_booking_status(cls, v):
        """Validate booking status values."""
        valid_statuses = ['CONFIRMED', 'CANCELLED', 'REVERSED', 'PENDING']
        if v.upper() not in valid_statuses:
            raise ValueError(f"Invalid booking status. Must be one of: {valid_statuses}")
        return v.upper()
    
    @validator('payment_mode')
    def validate_payment_mode(cls, v):
        """Validate payment mode values."""
        valid_modes = ['CASH', 'CARD', 'ONLINE', 'UPI', 'WALLET']
        if v.upper() not in valid_modes:
            raise ValueError(f"Invalid payment mode. Must be one of: {valid_modes}")
        return v.upper()


class BookingUploadResponse(BaseModel):
    """Response schema for booking data upload."""
    
    success: bool = Field(..., description="Upload success status")
    rows_processed: int = Field(..., description="Number of rows processed")
    message: str = Field(..., description="Response message")
    errors: Optional[List[str]] = Field(default=None, description="Any validation errors")


class BookingSummary(BaseModel):
    """Schema for booking summary statistics."""
    
    total_bookings: int = Field(..., description="Total number of bookings")
    total_customers: int = Field(..., description="Total number of unique customers")
    total_revenue: float = Field(..., description="Total revenue")
    cancellation_rate: float = Field(..., ge=0, le=100, description="Cancellation rate percentage")
    repeat_customer_rate: float = Field(..., ge=0, le=100, description="Repeat customer rate percentage")
    avg_booking_value: float = Field(..., ge=0, description="Average booking value")
    avg_lead_days: float = Field(..., description="Average lead time in days")
    patterns: Optional['CustomerPatterns'] = Field(default=None, description="Booking patterns including daily and monthly data")
    top_activities: Optional[Dict[str, int]] = Field(default=None, description="Top 5 most popular activities")
    monthly_trend: Optional[Dict[str, int]] = Field(default=None, description="Monthly booking trends")
    
    # Monthly growth metrics
    total_revenue_growth: Optional[float] = Field(default=None, description="Monthly growth percentage for total revenue")
    total_bookings_growth: Optional[float] = Field(default=None, description="Monthly growth percentage for total bookings")
    avg_booking_value_growth: Optional[float] = Field(default=None, description="Monthly growth percentage for average booking value")
    conversion_rate_growth: Optional[float] = Field(default=None, description="Monthly growth percentage for conversion rate")
    current_month: Optional[str] = Field(default=None, description="Current month being analyzed")
    previous_month: Optional[str] = Field(default=None, description="Previous month for comparison")
    current_month_metrics: Optional[Dict[str, float]] = Field(default=None, description="Current month metrics")
    previous_month_metrics: Optional[Dict[str, float]] = Field(default=None, description="Previous month metrics")


class CustomerPatterns(BaseModel):
    """Schema for customer booking patterns."""
    
    hourly_bookings: Dict[int, int] = Field(..., description="Bookings by hour")
    daily_bookings: Dict[int, int] = Field(..., description="Bookings by day of week")
    monthly_bookings: Dict[int, int] = Field(..., description="Bookings by month")
    seasonal_bookings: Dict[str, int] = Field(..., description="Bookings by season")
    activity_popularity: Dict[str, int] = Field(..., description="Activity popularity")
    weekend_vs_weekday: Dict[str, int] = Field(..., description="Weekend vs weekday bookings")
    lead_time_distribution: Dict[str, int] = Field(..., description="Lead time distribution")


class RFMCustomer(BaseModel):
    """Schema for RFM analysis customer data."""
    
    customer_name: str = Field(..., description="Customer name")
    recency: int = Field(..., ge=0, description="Days since last booking")
    frequency: int = Field(..., ge=0, description="Number of bookings")
    monetary: float = Field(..., ge=0, description="Total amount spent")
    r_score: int = Field(..., ge=1, le=5, description="Recency score (1-5)")
    f_score: int = Field(..., ge=1, le=5, description="Frequency score (1-5)")
    m_score: int = Field(..., ge=1, le=5, description="Monetary score (1-5)")
    rfm_score: str = Field(..., description="Combined RFM score")
    customer_segment: str = Field(..., description="Customer segment classification")
    payment_abandon_rate: Optional[float] = Field(default=None, description="Payment abandonment rate")
    explicit_cancel_rate: Optional[float] = Field(default=None, description="Explicit cancellation rate")


class PredictionRequest(BaseModel):
    """Schema for prediction requests."""
    
    prediction_type: str = Field(..., description="Type of prediction to make")
    confidence_threshold: Optional[float] = Field(
        default=0.7, 
        ge=0, 
        le=1, 
        description="Minimum confidence threshold for predictions"
    )
    days: Optional[int] = Field(default=30, ge=1, le=365, description="Number of days for forecasting")


class CustomerBookingRecord(BaseModel):
    """Schema for individual customer booking records."""
    
    booking_id: Optional[str] = Field(default=None, description="Unique booking identifier")
    booking_status: str = Field(..., description="Booking status")
    activity: str = Field(..., description="Activity type")
    booking_amount: float = Field(..., ge=0, description="Booking amount")
    person_count: int = Field(..., ge=1, description="Number of persons")
    payment_mode: str = Field(..., description="Payment mode")
    booked_for_date: str = Field(..., description="Date for which booking is made")
    booking_timestamp: str = Field(..., description="When booking was made")
    lead_time_days: Optional[int] = Field(default=None, description="Days between booking and activity")
    is_cancelled: bool = Field(..., description="Whether booking was cancelled")
    is_explicit_cancel: Optional[bool] = Field(default=None, description="Whether it was an explicit cancellation")
    is_payment_abandon: Optional[bool] = Field(default=None, description="Whether payment was abandoned")


class CustomerAnalysis(BaseModel):
    """Schema for comprehensive customer analysis."""
    
    customer_name: str = Field(..., description="Customer name")
    total_bookings: int = Field(..., ge=0, description="Total number of bookings")
    total_spent: float = Field(..., ge=0, description="Total amount spent")
    avg_booking_value: float = Field(..., ge=0, description="Average booking value")
    first_booking_date: str = Field(..., description="Date of first booking")
    last_booking_date: str = Field(..., description="Date of last booking")
    customer_tenure_days: int = Field(..., ge=0, description="Days since first booking")
    booking_frequency: float = Field(..., ge=0, description="Bookings per month")
    cancellation_rate: float = Field(..., ge=0, le=100, description="Cancellation rate percentage")
    explicit_cancel_rate: Optional[float] = Field(default=None, ge=0, le=100, description="Explicit cancellation rate")
    payment_abandon_rate: Optional[float] = Field(default=None, ge=0, le=100, description="Payment abandonment rate")
    preferred_activities: Dict[str, int] = Field(..., description="Activity preferences with counts")
    preferred_days: Dict[str, int] = Field(..., description="Preferred booking days")
    preferred_payment_modes: Dict[str, int] = Field(..., description="Preferred payment methods")
    avg_lead_time_days: float = Field(..., description="Average lead time in days")
    customer_segment: str = Field(..., description="Customer segment classification")
    risk_score: float = Field(..., ge=0, le=1, description="Overall risk score")
    all_booking_records: List[CustomerBookingRecord] = Field(..., description="All booking records for this customer")


class PredictionResult(BaseModel):
    """Schema for prediction results."""
    
    customer: str = Field(..., description="Customer name")
    probability: float = Field(..., ge=0, le=1, description="Prediction probability")
    confidence: str = Field(..., description="Confidence level (high/medium/low)")
    recommendation: Optional[str] = Field(default=None, description="Recommended action")


class ComprehensiveCustomerAnalysis(BaseModel):
    """Schema for comprehensive customer analysis results."""
    
    customer_analysis: CustomerAnalysis = Field(..., description="Detailed customer analysis")
    predictions: Dict[str, PredictionResult] = Field(..., description="All prediction types for this customer")
    ai_insights: Optional[Dict[str, Any]] = Field(default=None, description="AI-generated insights")
    recommendations: List[str] = Field(..., description="Specific recommendations for this customer")


class AIAnalysisRequest(BaseModel):
    """Schema for AI analysis requests."""
    
    analysis_type: str = Field(default="comprehensive", description="Type of analysis to perform")
    include_recommendations: bool = Field(default=True, description="Include AI recommendations")
    focus_areas: Optional[List[str]] = Field(default=None, description="Specific areas to focus on")


class RecommendationItem(BaseModel):
    """Schema for individual recommendation items."""
    
    issue: str = Field(..., description="Issue identified")
    action: str = Field(..., description="Recommended action")
    impact: str = Field(..., description="Expected impact")
    timeline: str = Field(..., description="Implementation timeline")
    priority_category: str = Field(..., description="Priority category")
    priority_score: int = Field(..., ge=1, le=5, description="Priority score")


class RecommendationRequest(BaseModel):
    """Schema for recommendation generation requests."""
    
    recommendation_type: str = Field(
        default="comprehensive", 
        description="Type of recommendations to generate"
    )
    focus_areas: Optional[List[str]] = Field(
        default=None, 
        description="Specific areas to focus on (e.g., 'cancellation', 'revenue', 'customer_retention')"
    )
    priority_levels: Optional[List[str]] = Field(
        default=None,
        description="Priority levels to include (e.g., 'critical', 'high_priority', 'opportunities')"
    )
    time_horizon: Optional[str] = Field(
        default="short_term",
        description="Time horizon for recommendations (short_term, medium_term, long_term)"
    )
    customer_segments: Optional[List[str]] = Field(
        default=None,
        description="Customer segments to focus on (e.g., 'high_value', 'at_risk', 'new_customers')"
    )
    min_impact_threshold: Optional[float] = Field(
        default=0.1,
        ge=0,
        le=1,
        description="Minimum expected impact threshold for recommendations"
    )
    include_ai_insights: bool = Field(
        default=True,
        description="Include AI-powered insights and recommendations"
    )
    include_ml_predictions: bool = Field(
        default=True,
        description="Include ML-based predictions in recommendations"
    )
    custom_filters: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Custom filters for data analysis (e.g., date_range, activity_types)"
    )


class AIRecommendations(BaseModel):
    """Schema for AI-generated recommendations."""
    
    summary: Dict[str, Any] = Field(..., description="Summary statistics")
    recommendations_by_category: Dict[str, List[RecommendationItem]] = Field(
        ..., description="Recommendations grouped by category"
    )
    prioritized_recommendations: List[RecommendationItem] = Field(
        ..., description="All recommendations sorted by priority"
    )
    implementation_roadmap: Dict[str, List[RecommendationItem]] = Field(
        ..., description="Implementation timeline"
    )
    request_parameters: Optional[RecommendationRequest] = Field(
        default=None,
        description="Parameters used to generate these recommendations"
    )


class RecentBooking(BaseModel):
    """Schema for individual recent booking record."""
    
    customer_name: str = Field(..., description="Customer name")
    booking_status: str = Field(..., description="Booking status")
    activity: str = Field(..., description="Activity type")
    booking_amount: float = Field(..., ge=0, description="Booking amount")
    person_count: int = Field(..., ge=1, description="Number of persons")
    payment_mode: str = Field(..., description="Payment mode")
    booked_for_date: Optional[str] = Field(default=None, description="Date for which booking is made")
    booking_timestamp: Optional[str] = Field(default=None, description="When booking was made")
    lead_time_days: Optional[int] = Field(default=None, description="Days between booking and activity")
    is_cancelled: bool = Field(..., description="Whether booking was cancelled")


class RecentBookingsResponse(BaseModel):
    """Response schema for recent bookings."""
    
    recent_bookings: List[RecentBooking] = Field(..., description="List of recent bookings")
    total_count: int = Field(..., description="Total number of recent bookings returned")
    total_bookings: int = Field(..., description="Total number of bookings in dataset")
    message: str = Field(..., description="Response message")


class VendorInfo(BaseModel):
    """Schema for vendor information."""
    
    vendor_id: str = Field(..., description="Vendor ID")
    vendor_name: str = Field(..., description="Vendor name")


class VendorResponse(BaseModel):
    """Response schema for vendor information."""
    
    vendors: List[VendorInfo] = Field(..., description="List of vendor information")


class AskRequest(BaseModel):
    """Request schema for the ask API."""
    
    question: str = Field(..., description="Natural language question from user", min_length=1, max_length=1000)
    vendor_id: str = Field(..., description="Vendor ID to scope the query", min_length=1)


class AskResponse(BaseModel):
    """Response schema for the ask API."""
    
    answer: str = Field(..., description="Natural language response to the user's question")

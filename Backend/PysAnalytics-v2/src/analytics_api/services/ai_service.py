"""
AI service for advanced analytics and recommendations.
"""

import os
import json
import pandas as pd
from typing import Dict, List, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

from ..core.exceptions import AIServiceError
from ..core.logging import logger
from ..core.config import settings


class AIService:
    """AI service for advanced analytics and recommendations."""
    
    def __init__(self):
        load_dotenv()
        self.api_key = settings.openai_api_key or os.getenv("OPENAI_API_KEY")
        self.model = settings.ai_model
        self.client = None
        self._validate_api_key()
    
    def _validate_api_key(self):
        """Validate OpenAI API key and initialize client."""
        if not self.api_key:
            logger.warning("OpenAI API key not found. AI features will be disabled.")
        else:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI API key loaded successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {str(e)}")
                self.client = None
    
    def _is_ai_available(self) -> bool:
        """Check if AI service is available."""
        return self.client is not None
    
    def analyze_booking_data(self, df: pd.DataFrame, analysis_type: str = 'comprehensive') -> Dict[str, Any]:
        """
        Analyze booking data using AI.
        
        Args:
            df: Preprocessed booking data
            analysis_type: Type of analysis to perform
            
        Returns:
            AI analysis results
            
        Raises:
            AIServiceError: If AI analysis fails
        """
        if not self._is_ai_available():
            raise AIServiceError("OpenAI API key not configured or client not available")
        
        try:
            summary = self._create_data_summary(df)
            
            prompt = f"""You are a sports-venue revenue analyst.
            Booking summary: {json.dumps(summary)}
            Write a {analysis_type} report and FIVE bullet recommendations."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=0.7,
                max_tokens=800
            )
            
            logger.info("Successfully generated AI analysis")
            return {
                'analysis': response.choices[0].message.content,
                'analysis_type': analysis_type,
                'data_summary': summary
            }
            
        except Exception as e:
            logger.error(f"AI analysis failed: {str(e)}")
            raise AIServiceError(f"AI analysis failed: {str(e)}")
    
    def generate_customer_recommendations(self, df: pd.DataFrame, customer_name: str) -> Dict[str, Any]:
        """
        Generate personalized booking recommendations for a customer.
        
        Args:
            df: Preprocessed booking data
            customer_name: Name of the customer
            
        Returns:
            Customer-specific recommendations
            
        Raises:
            AIServiceError: If recommendation generation fails
        """
        if not self._is_ai_available():
            raise AIServiceError("OpenAI API key not configured or client not available")
        
        try:
            patterns = self._analyze_customer_patterns(df, customer_name)
            
            if "error" in patterns:
                return patterns
            
            # Create comprehensive customer profile for AI analysis
            customer_profile = {
                "customer_name": customer_name,
                "booking_patterns": patterns,
                "venue_context": {
                    "total_venue_bookings": len(df),
                    "popular_activities": df["Activity"].value_counts()[:10].to_dict(),
                    "busy_days": df["BookedForDate"].apply(
                        lambda x: pd.to_datetime(x).day_name()
                    ).value_counts().to_dict()
                }
            }
            
            # Enhanced AI prompt for customer recommendations
            prompt = f"""You are an AI booking recommendation engine for a sports venue.

            CUSTOMER PROFILE:
            {json.dumps(customer_profile, indent=2)}

            ANALYSIS TASK:
            Based on this customer's booking history and patterns, provide personalized recommendations:

            1. BOOKING FREQUENCY ANALYSIS:
            - Identify if the customer is booking less frequently than their historical pattern
            - Suggest optimal booking frequency based on their past behavior

            2. MISSED OPPORTUNITIES:
            - Identify time periods where the customer typically books but hasn't recently
            - Highlight preferred activities they haven't booked in a while

            3. PERSONALIZED RECOMMENDATIONS:
            - Suggest 5 specific future booking opportunities with dates, activities, and time slots
            - Base suggestions on their preferred days, activities, and typical booking frequency
            - Consider seasonal patterns and venue availability trends

            4. ENGAGEMENT STRATEGIES:
            - Recommend timing for outreach (when they typically book)
            - Suggest promotional offers based on their activity preferences
            - Identify potential reasons for reduced booking frequency

            FORMAT YOUR RESPONSE AS:
            - Pattern Analysis (3-4 bullet points)
            - Missed Opportunities (3-5 specific observations)
            - Recommended Future Bookings (5 specific suggestions with reasoning)
            - Engagement Strategy (3-4 actionable recommendations)

            Be specific, data-driven, and actionable in your recommendations."""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=0.3,
                max_tokens=1200
            )
            
            logger.info(f"Successfully generated recommendations for customer: {customer_name}")
            return {
                'customer_name': customer_name,
                'recommendations': response.choices[0].message.content,
                'customer_patterns': patterns
            }
            
        except Exception as e:
            logger.error(f"Customer recommendation generation failed: {str(e)}")
            raise AIServiceError(f"Failed to generate customer recommendations: {str(e)}")
    
    def analyze_all_customers_for_recommendations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate recommendations for all customers with booking history.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            Comprehensive customer analysis and recommendations
            
        Raises:
            AIServiceError: If analysis fails
        """
        if not self._is_ai_available():
            raise AIServiceError("OpenAI API key not configured or client not available")
        
        try:
            customers = df["CustomerName"].unique()
            customer_recommendations = {}
            
            # Generate recommendations for each customer
            for customer in customers:
                try:
                    recommendations = self.generate_customer_recommendations(df, customer)
                    if "error" not in recommendations:
                        customer_recommendations[customer] = recommendations
                except Exception as e:
                    logger.warning(f"Failed to generate recommendations for {customer}: {str(e)}")
                    continue
            
            # Generate summary insights
            summary_prompt = f"""You are analyzing booking patterns for {len(customer_recommendations)} customers.

            Based on the individual customer analyses, provide:

            1. OVERALL PATTERNS:
            - Common booking decline patterns across customers
            - Seasonal trends affecting multiple customers
            - Most common missed opportunities

            2. VENUE RECOMMENDATIONS:
            - Strategies to re-engage customers who are booking less frequently
            - Optimal times for promotional campaigns
            - Activity-specific recommendations to boost bookings

            3. PRIORITY CUSTOMERS:
            - Identify customer segments that need immediate attention
            - Suggest personalized outreach timing

            Keep the analysis strategic and actionable for venue management."""

            summary_response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': summary_prompt}],
                temperature=0.4,
                max_tokens=1000
            )
            
            logger.info(f"Successfully analyzed {len(customer_recommendations)} customers")
            return {
                'individual_recommendations': customer_recommendations,
                'summary_insights': summary_response.choices[0].message.content,
                'total_customers_analyzed': len(customer_recommendations)
            }
            
        except Exception as e:
            logger.error(f"Customer analysis failed: {str(e)}")
            raise AIServiceError(f"Failed to analyze customers: {str(e)}")
    
    def _create_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Create a summary of the booking data for AI analysis."""
        try:
            return {
                'rows': len(df),
                'from': str(df["BookedForDate"].min()),
                'to': str(df["BookedForDate"].max()),
                'cancel%': (df["BookingStatus"].str.contains("CANCEL")).mean() * 100,
                'repeat%': (df.duplicated("CustomerName")).mean() * 100,
                'sports': df["Activity"].value_counts()[:5].to_dict(),
                'total_revenue': df['BookingAmount'].sum() if 'BookingAmount' in df.columns else 0,
                'avg_booking_value': df['BookingAmount'].mean() if 'BookingAmount' in df.columns else 0
            }
        except Exception as e:
            logger.error(f"Failed to create data summary: {str(e)}")
            return {'error': 'Failed to create data summary'}
    
    def _analyze_customer_patterns(self, df: pd.DataFrame, customer_name: str) -> Dict[str, Any]:
        """Analyze individual customer booking patterns."""
        try:
            customer_data = df[df["CustomerName"] == customer_name].copy()
            
            if len(customer_data) == 0:
                return {"error": "No booking history found for customer"}
            
            # Convert BookedForDate to datetime for analysis
            customer_data["BookedForDate"] = pd.to_datetime(customer_data["BookedForDate"])
            customer_data = customer_data.sort_values("BookedForDate")
            
            # Pattern analysis
            patterns = {
                'total_bookings': len(customer_data),
                'date_range': {
                    'first_booking': str(customer_data["BookedForDate"].min()),
                    'last_booking': str(customer_data["BookedForDate"].max())
                },
                'preferred_activities': customer_data["Activity"].value_counts().to_dict(),
                'booking_frequency': self._calculate_booking_frequency(customer_data),
                'preferred_days': customer_data["BookedForDate"].dt.day_name().value_counts().to_dict(),
                'cancellation_rate': (customer_data["BookingStatus"].str.contains("CANCEL", na=False)).mean() * 100,
                'seasonal_patterns': self._analyze_seasonal_patterns(customer_data),
                'booking_gaps': self._identify_booking_gaps(customer_data)
            }
            
            return patterns
            
        except Exception as e:
            logger.error(f"Failed to analyze customer patterns for {customer_name}: {str(e)}")
            return {"error": f"Failed to analyze customer patterns: {str(e)}"}
    
    def _calculate_booking_frequency(self, customer_data: pd.DataFrame) -> Dict[str, Any]:
        """Calculate average days between bookings."""
        if len(customer_data) < 2:
            return {"avg_days_between_bookings": None}
        
        customer_data = customer_data.sort_values("BookedForDate")
        date_diffs = customer_data["BookedForDate"].diff().dropna()
        avg_frequency = date_diffs.mean().days if not date_diffs.empty else None
        
        return {
            "avg_days_between_bookings": avg_frequency,
            "most_common_gap": date_diffs.mode().iloc[0].days if not date_diffs.empty and not date_diffs.mode().empty else None
        }
    
    def _analyze_seasonal_patterns(self, customer_data: pd.DataFrame) -> Dict[str, Any]:
        """Identify seasonal booking patterns."""
        customer_data["Month"] = customer_data["BookedForDate"].dt.month
        customer_data["Quarter"] = customer_data["BookedForDate"].dt.quarter
        
        return {
            "monthly_distribution": customer_data["Month"].value_counts().to_dict(),
            "quarterly_distribution": customer_data["Quarter"].value_counts().to_dict()
        }
    
    def _identify_booking_gaps(self, customer_data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify periods where customer didn't book but typically would."""
        customer_data = customer_data.sort_values("BookedForDate")
        
        gaps = []
        for i in range(1, len(customer_data)):
            gap_days = (customer_data.iloc[i]["BookedForDate"] - customer_data.iloc[i-1]["BookedForDate"]).days
            if gap_days > 30:  # Consider gaps longer than 30 days
                gaps.append({
                    "gap_start": str(customer_data.iloc[i-1]["BookedForDate"]),
                    "gap_end": str(customer_data.iloc[i]["BookedForDate"]),
                    "gap_duration_days": gap_days
                })
        
        return gaps
"""
Machine Learning service for predictions and recommendations.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from ..core.exceptions import ModelTrainingError, PredictionError
from ..core.logging import logger
from ..models.booking import PredictionResult, RecommendationItem


class MLService:
    """Machine Learning service for booking predictions and recommendations."""
    
    def __init__(self):
        self.cancel_model = None
        self.repeat_model = None
        self.churn_model = None
        self.explicit_cancel_model = None
        self.payment_abandon_model = None
        self.preprocessor = None
        self._is_trained = False
    
    def train_models(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Train ML models with separate cancellation types.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            Training results and model performance metrics
            
        Raises:
            ModelTrainingError: If model training fails
        """
        try:
            X = self._prepare_features(df)
            
            # Separate target variables for different cancellation types
            y_explicit_cancel = df["is_explicit_cancel"] if "is_explicit_cancel" in df.columns else df["BookingStatus"].str.contains("CANCEL", case=False, na=False)
            y_payment_abandon = df["is_payment_abandon"] if "is_payment_abandon" in df.columns else df["BookingStatus"].str.contains("REVERSE", case=False, na=False)
            y_any_cancel = df["is_cancelled"]
            y_repeat = df["is_repeat_customer"]
            
            # Churn definition
            df['days_since_last'] = (
                df["BookingTimeStamp"].max() - 
                df.groupby('CustomerName')['BookingTimeStamp'].transform('max')
            ).dt.days
            y_churn = (df['days_since_last'] > 30) & (df.groupby('CustomerName')['BookingAmount'].transform('count') < 2)
            
            # Train separate models
            self.explicit_cancel_model = RandomForestClassifier(200, random_state=42).fit(X, y_explicit_cancel)
            self.payment_abandon_model = RandomForestClassifier(200, random_state=42).fit(X, y_payment_abandon)
            self.cancel_model = RandomForestClassifier(200, random_state=42).fit(X, y_any_cancel)
            self.repeat_model = RandomForestClassifier(200, random_state=42).fit(X, y_repeat)
            self.churn_model = RandomForestClassifier(200, random_state=42).fit(X, y_churn)
            
            self._is_trained = True
            
            # Calculate model performance metrics
            performance = self._calculate_model_performance(df, X, {
                'explicit_cancel': y_explicit_cancel,
                'payment_abandon': y_payment_abandon,
                'any_cancel': y_any_cancel,
                'repeat': y_repeat,
                'churn': y_churn
            })
            
            logger.info("Successfully trained all ML models")
            return {
                'success': True,
                'models_trained': ['explicit_cancel', 'payment_abandon', 'any_cancel', 'repeat', 'churn'],
                'performance': performance,
                'training_samples': len(df)
            }
            
        except Exception as e:
            logger.error(f"Model training failed: {str(e)}")
            raise ModelTrainingError(f"Failed to train models: {str(e)}")
    
    def _prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """Prepare features for model training and prediction."""
        df_proc = df.copy()
        df_proc["BookedForDate"] = pd.to_datetime(df_proc["BookedForDate"])
        df_proc["BookingTimeStamp"] = pd.to_datetime(df_proc["BookingTimeStamp"])
        df_proc["month"] = df_proc["BookedForDate"].dt.month
        df_proc["lead_time"] = (
            df_proc["BookedForDate"] - df_proc["BookingTimeStamp"].dt.normalize()
        ).dt.days
        
        # Define feature columns
        numeric_features = ["PersonCount", "lead_time", "BookingAmount"]
        categorical_features = ["PaymentMode", "Activity", "month"]
        
        # Create preprocessor
        self.preprocessor = ColumnTransformer([
            ("numeric", Pipeline([
                ("impute", SimpleImputer()),
                ("scale", StandardScaler())
            ]), numeric_features),
            ("categorical", Pipeline([
                ("impute", SimpleImputer(strategy='most_frequent')),
                ("encode", OneHotEncoder(handle_unknown='ignore'))
            ]), categorical_features)
        ])
        
        # Fit and transform
        X = self.preprocessor.fit_transform(df_proc)
        return X
    
    def _calculate_model_performance(self, df: pd.DataFrame, X: np.ndarray, targets: Dict[str, pd.Series]) -> Dict[str, float]:
        """Calculate model performance metrics."""
        performance = {}
        
        models = {
            'explicit_cancel': self.explicit_cancel_model,
            'payment_abandon': self.payment_abandon_model,
            'any_cancel': self.cancel_model,
            'repeat': self.repeat_model,
            'churn': self.churn_model
        }
        
        for model_name, model in models.items():
            if model is not None and model_name in targets:
                try:
                    y_true = targets[model_name]
                    y_pred = model.predict(X)
                    accuracy = (y_pred == y_true).mean()
                    performance[f"{model_name}_accuracy"] = float(accuracy)
                except Exception as e:
                    logger.warning(f"Could not calculate performance for {model_name}: {str(e)}")
                    performance[f"{model_name}_accuracy"] = 0.0
        
        return performance
    
    def predict_cancellations(self, df: pd.DataFrame) -> List[PredictionResult]:
        """
        Predict cancellation probability for customers.
        
        Args:
            df: Booking data for prediction
            
        Returns:
            List of prediction results
            
        Raises:
            PredictionError: If prediction fails
        """
        return self._predict(df, self.cancel_model, "cancellation")
    
    def predict_repeat_bookings(self, df: pd.DataFrame) -> List[PredictionResult]:
        """Predict repeat booking probability for customers."""
        return self._predict(df, self.repeat_model, "repeat_booking")
    
    def predict_churn_risk(self, df: pd.DataFrame) -> List[PredictionResult]:
        """Predict churn risk for customers."""
        return self._predict(df, self.churn_model, "churn")
    
    def predict_payment_abandonment(self, df: pd.DataFrame) -> List[PredictionResult]:
        """Predict payment abandonment probability for customers."""
        return self._predict(df, self.payment_abandon_model, "payment_abandonment")
    
    def predict_explicit_cancellations(self, df: pd.DataFrame) -> List[PredictionResult]:
        """Predict explicit cancellation probability for customers."""
        return self._predict(df, self.explicit_cancel_model, "explicit_cancellation")
    
    def _predict(self, df: pd.DataFrame, model: RandomForestClassifier, prediction_type: str) -> List[PredictionResult]:
        """
        Generic prediction method.
        
        Args:
            df: Data for prediction
            model: Trained model
            prediction_type: Type of prediction
            
        Returns:
            List of prediction results
        """
        if not self._is_trained or model is None:
            raise PredictionError("Models not trained yet")
        
        try:
            # Prepare features
            df_prepared = self._prepare_prediction_data(df)
            X = self.preprocessor.transform(df_prepared)
            
            # Get probabilities
            prob_matrix = model.predict_proba(X)
            if prob_matrix.shape[1] > 1:
                probabilities = prob_matrix[:, 1]  # Probability of positive class
            else:
                probabilities = prob_matrix[:, 0]  # Use available column
            
            # Create prediction results
            results = []
            for customer, prob in zip(df["CustomerName"], probabilities):
                confidence = self._determine_confidence(prob)
                recommendation = self._get_recommendation(prediction_type, prob, confidence)
                
                results.append(PredictionResult(
                    customer=customer,
                    probability=round(float(prob), 3),
                    confidence=confidence,
                    recommendation=recommendation
                ))
            
            logger.info(f"Successfully generated {len(results)} {prediction_type} predictions")
            return results
            
        except Exception as e:
            logger.error(f"Prediction failed for {prediction_type}: {str(e)}")
            raise PredictionError(f"Failed to generate {prediction_type} predictions: {str(e)}")
    
    def _prepare_prediction_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for prediction."""
        df_proc = df.copy()
        df_proc["BookedForDate"] = pd.to_datetime(df_proc["BookedForDate"])
        df_proc["BookingTimeStamp"] = pd.to_datetime(df_proc["BookingTimeStamp"])
        df_proc["month"] = df_proc["BookedForDate"].dt.month
        df_proc["lead_time"] = (
            df_proc["BookedForDate"] - df_proc["BookingTimeStamp"].dt.normalize()
        ).dt.days
        
        feature_columns = ["PersonCount", "lead_time", "BookingAmount", "PaymentMode", "Activity", "month"]
        return df_proc[feature_columns]
    
    def _determine_confidence(self, probability: float) -> str:
        """Determine confidence level based on probability."""
        if probability >= 0.8:
            return "high"
        elif probability >= 0.6:
            return "medium"
        else:
            return "low"
    
    def _get_recommendation(self, prediction_type: str, probability: float, confidence: str) -> str:
        """Get recommendation based on prediction type and probability."""
        recommendations = {
            "cancellation": {
                "high": "Immediate intervention required - high cancellation risk",
                "medium": "Monitor closely - moderate cancellation risk",
                "low": "Low risk - standard monitoring"
            },
            "repeat_booking": {
                "high": "High likelihood of repeat booking - maintain engagement",
                "medium": "Moderate repeat potential - nurture relationship",
                "low": "Low repeat likelihood - re-engagement needed"
            },
            "churn": {
                "high": "High churn risk - immediate retention action required",
                "medium": "Moderate churn risk - proactive engagement needed",
                "low": "Low churn risk - maintain current relationship"
            },
            "payment_abandonment": {
                "high": "High payment abandonment risk - improve checkout process",
                "medium": "Moderate abandonment risk - optimize payment flow",
                "low": "Low abandonment risk - current process working well"
            },
            "explicit_cancellation": {
                "high": "High explicit cancellation risk - address service issues",
                "medium": "Moderate cancellation risk - improve service quality",
                "low": "Low cancellation risk - service quality is good"
            }
        }
        
        return recommendations.get(prediction_type, {}).get(confidence, "No specific recommendation")
    
    def generate_recommendations(self, df: pd.DataFrame, request_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate comprehensive business recommendations based on booking data analysis.
        
        Args:
            df: Preprocessed booking data
            request_params: Optional parameters to customize recommendation generation
            
        Returns:
            Dictionary containing categorized recommendations
        """
        try:
            # Parse request parameters
            params = request_params or {}
            focus_areas = params.get('focus_areas', [])
            priority_levels = params.get('priority_levels', ['critical', 'high_priority', 'opportunities'])
            time_horizon = params.get('time_horizon', 'short_term')
            customer_segments = params.get('customer_segments', [])
            min_impact_threshold = params.get('min_impact_threshold', 0.1)
            include_ai_insights = params.get('include_ai_insights', True)
            include_ml_predictions = params.get('include_ml_predictions', True)
            custom_filters = params.get('custom_filters', {})
            
            # Apply custom filters to data if provided
            filtered_df = self._apply_custom_filters(df, custom_filters)
            
            recommendations = {
                'critical': [],
                'high_priority': [],
                'opportunities': [],
                'operational': [],
                'strategic': [],
                'customer_education': []
            }
            
            # Generate recommendations based on focus areas and parameters
            if not focus_areas or 'cancellation' in focus_areas:
                self._generate_cancellation_recommendations(filtered_df, recommendations, priority_levels, min_impact_threshold)
            
            if not focus_areas or 'revenue' in focus_areas:
                self._generate_revenue_recommendations(filtered_df, recommendations, priority_levels, time_horizon, min_impact_threshold)
            
            if not focus_areas or 'customer_retention' in focus_areas:
                self._generate_customer_retention_recommendations(filtered_df, recommendations, priority_levels, customer_segments, min_impact_threshold)
            
            if not focus_areas or 'operational' in focus_areas:
                self._generate_operational_recommendations(filtered_df, recommendations, priority_levels, time_horizon, min_impact_threshold)
            
            # Include ML predictions if requested
            if include_ml_predictions:
                self._add_ml_based_recommendations(filtered_df, recommendations, priority_levels, min_impact_threshold)
            
            # Filter recommendations based on priority levels
            filtered_recommendations = {}
            for category in recommendations:
                if category in priority_levels:
                    filtered_recommendations[category] = recommendations[category]
                else:
                    filtered_recommendations[category] = []
            
            # Create summary
            all_recommendations = []
            for category, recs in filtered_recommendations.items():
                for rec in recs:
                    all_recommendations.append(rec)
            
            all_recommendations.sort(key=lambda x: x.priority_score, reverse=True)
            
            summary = {
                'total_recommendations': len(all_recommendations),
                'critical_issues': len(filtered_recommendations['critical']),
                'high_priority_items': len(filtered_recommendations['high_priority']),
                'growth_opportunities': len(filtered_recommendations['opportunities']),
                'quick_wins': len([r for r in all_recommendations if 'week' in r.timeline]),
                'estimated_revenue_impact': self._estimate_revenue_impact(filtered_df, all_recommendations),
                'top_3_actions': [rec.dict() for rec in all_recommendations[:3]],
                'parameters_used': params
            }
            
            logger.info(f"Successfully generated {len(all_recommendations)} business recommendations with parameters: {params}")
            
            return {
                'summary': summary,
                'recommendations_by_category': {
                    category: [rec.dict() for rec in recs] 
                    for category, recs in filtered_recommendations.items()
                },
                'prioritized_recommendations': [rec.dict() for rec in all_recommendations],
                'request_parameters': params
            }
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations: {str(e)}")
            raise PredictionError(f"Failed to generate recommendations: {str(e)}")
    
    def _estimate_revenue_impact(self, df: pd.DataFrame, recommendations: List[RecommendationItem]) -> float:
        """Estimate total potential revenue impact from recommendations."""
        total_revenue = df['BookingAmount'].sum() if 'BookingAmount' in df.columns else 0
        
        # Conservative estimate: 10-30% revenue improvement from implementing recommendations
        num_critical = len([r for r in recommendations if r.priority_category == 'critical'])
        num_high = len([r for r in recommendations if r.priority_category == 'high_priority'])
        num_opportunities = len([r for r in recommendations if r.priority_category == 'opportunities'])
        
        # Weighted impact calculation
        impact_multiplier = (num_critical * 0.15) + (num_high * 0.08) + (num_opportunities * 0.05)
        impact_multiplier = min(impact_multiplier, 0.4)  # Cap at 40% improvement
        
        return total_revenue * impact_multiplier
    
    def _apply_custom_filters(self, df: pd.DataFrame, custom_filters: Dict[str, Any]) -> pd.DataFrame:
        """Apply custom filters to the dataframe."""
        filtered_df = df.copy()
        
        if not custom_filters:
            return filtered_df
        
        # Date range filter
        if 'date_range' in custom_filters:
            date_range = custom_filters['date_range']
            if 'start_date' in date_range:
                filtered_df = filtered_df[filtered_df['BookedForDate'] >= date_range['start_date']]
            if 'end_date' in date_range:
                filtered_df = filtered_df[filtered_df['BookedForDate'] <= date_range['end_date']]
        
        # Activity types filter
        if 'activity_types' in custom_filters:
            filtered_df = filtered_df[filtered_df['Activity'].isin(custom_filters['activity_types'])]
        
        # Customer segments filter
        if 'customer_segments' in custom_filters:
            segments = custom_filters['customer_segments']
            if 'high_value' in segments:
                avg_amount = filtered_df['BookingAmount'].mean()
                filtered_df = filtered_df[filtered_df['BookingAmount'] >= avg_amount * 1.5]
            if 'at_risk' in segments:
                # Customers with recent cancellations or long gaps
                filtered_df = filtered_df[filtered_df['BookingStatus'].str.contains('CANCEL', na=False)]
        
        return filtered_df
    
    def _generate_cancellation_recommendations(self, df: pd.DataFrame, recommendations: Dict, priority_levels: List[str], min_impact_threshold: float):
        """Generate cancellation-focused recommendations."""
        if "is_payment_abandon" in df.columns and "is_explicit_cancel" in df.columns:
            payment_abandon_rate = df["is_payment_abandon"].mean()
            explicit_cancel_rate = df["is_explicit_cancel"].mean()
            
            if payment_abandon_rate > 0.15 and 'high_priority' in priority_levels:
                impact_score = payment_abandon_rate * 0.4
                if impact_score >= min_impact_threshold:
                    recommendations['high_priority'].append(RecommendationItem(
                        issue=f"High payment abandonment: {payment_abandon_rate:.1%} of customers reverse during payment",
                        action="Implement payment flow improvements and user education about waiting for completion",
                        impact=f"Reduce payment abandonment by 40% = {len(df) * payment_abandon_rate * 0.4:.0f} recovered bookings",
                        timeline="1 week",
                        priority_category="high_priority",
                        priority_score=4
                    ))
    
    def _generate_revenue_recommendations(self, df: pd.DataFrame, recommendations: Dict, priority_levels: List[str], time_horizon: str, min_impact_threshold: float):
        """Generate revenue-focused recommendations."""
        if "BookingTimeStamp" in df.columns and 'high_priority' in priority_levels:
            hourly_bookings = df["BookingTimeStamp"].dt.hour.value_counts()
            peak_hours = hourly_bookings.nlargest(3).index.tolist()
            peak_concentration = hourly_bookings.nlargest(3).sum() / len(df)
            
            if peak_concentration > 0.6:
                impact_score = 0.15  # 15% revenue increase potential
                if impact_score >= min_impact_threshold:
                    timeline = "1 week" if time_horizon == "short_term" else "1 month"
                    recommendations['high_priority'].append(RecommendationItem(
                        issue=f"High demand concentration: {peak_concentration:.1%} bookings in peak hours {peak_hours}",
                        action=f"Implement dynamic pricing: +25% during {peak_hours} hours, -15% off-peak",
                        impact=f"Potential revenue increase: ₹{df['BookingAmount'].sum() * 0.15:.0f}",
                        timeline=timeline,
                        priority_category="high_priority",
                        priority_score=4
                    ))
    
    def _generate_customer_retention_recommendations(self, df: pd.DataFrame, recommendations: Dict, priority_levels: List[str], customer_segments: List[str], min_impact_threshold: float):
        """Generate customer retention recommendations."""
        repeat_rate = df["is_repeat_customer"].mean() if "is_repeat_customer" in df.columns else 0
        
        if repeat_rate < 0.1 and 'critical' in priority_levels:
            recommendations['critical'].append(RecommendationItem(
                issue=f"CRITICAL: Only {repeat_rate:.1%} repeat customers",
                action="Launch immediate loyalty program with 20% returning customer discount",
                impact="Customer retention is business-critical",
                timeline="Within 3 days",
                priority_category="critical",
                priority_score=5
            ))
    
    def _generate_operational_recommendations(self, df: pd.DataFrame, recommendations: Dict, priority_levels: List[str], time_horizon: str, min_impact_threshold: float):
        """Generate operational recommendations."""
        if 'opportunities' in priority_levels:
            # Analyze booking patterns for operational improvements
            avg_lead_time = (pd.to_datetime(df['BookedForDate']) - pd.to_datetime(df['BookingTimeStamp'])).dt.days.mean()
            
            if avg_lead_time > 7:  # More than a week average lead time
                recommendations['opportunities'].append(RecommendationItem(
                    issue=f"Long average lead time: {avg_lead_time:.1f} days",
                    action="Implement last-minute booking incentives and real-time availability",
                    impact="Increase booking frequency and reduce planning friction",
                    timeline="2 weeks" if time_horizon == "short_term" else "1 month",
                    priority_category="opportunities",
                    priority_score=3
                ))
    
    def _add_ml_based_recommendations(self, df: pd.DataFrame, recommendations: Dict, priority_levels: List[str], min_impact_threshold: float):
        """Add ML-based recommendations using trained models."""
        if not self._is_trained:
            return
        
        try:
            # Get churn predictions
            churn_predictions = self.predict_churn_risk(df)
            high_churn_customers = [p for p in churn_predictions if p.probability >= 0.7]
            
            if high_churn_customers and 'high_priority' in priority_levels:
                recommendations['high_priority'].append(RecommendationItem(
                    issue=f"High churn risk detected for {len(high_churn_customers)} customers",
                    action="Implement immediate retention campaigns and personalized offers",
                    impact=f"Potential to retain {len(high_churn_customers)} high-value customers",
                    timeline="Within 1 week",
                    priority_category="high_priority",
                    priority_score=4
                ))
            
            # Get cancellation predictions
            cancel_predictions = self.predict_cancellations(df)
            high_cancel_risk = [p for p in cancel_predictions if p.probability >= 0.8]
            
            if high_cancel_risk and 'critical' in priority_levels:
                recommendations['critical'].append(RecommendationItem(
                    issue=f"Critical cancellation risk for {len(high_cancel_risk)} bookings",
                    action="Immediate intervention: personalized communication and service recovery",
                    impact=f"Prevent potential loss of {len(high_cancel_risk)} bookings",
                    timeline="Within 24 hours",
                    priority_category="critical",
                    priority_score=5
                ))
                
        except Exception as e:
            logger.warning(f"Failed to add ML-based recommendations: {str(e)}")

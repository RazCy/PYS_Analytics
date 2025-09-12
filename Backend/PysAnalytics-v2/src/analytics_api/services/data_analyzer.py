"""
Enhanced data analysis service for booking data.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings

from ..core.exceptions import DataProcessingError
from ..core.logging import logger
from ..models.booking import BookingSummary, CustomerPatterns, RFMCustomer

warnings.filterwarnings('ignore')


class DataAnalyzer:
    """Enhanced booking data analyzer with pattern analysis features."""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self._current_data: Optional[pd.DataFrame] = None
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enhanced preprocessing with pattern analysis features.
        
        Args:
            df: Raw booking data DataFrame
            
        Returns:
            Preprocessed DataFrame with additional features
            
        Raises:
            DataProcessingError: If preprocessing fails
        """
        try:
            df = df.copy()
            
            # Convert date columns
            df["BookedForDate"] = pd.to_datetime(df["BookedForDate"], errors='coerce')
            df["BookingTimeStamp"] = pd.to_datetime(df["BookingTimeStamp"], errors='coerce')
            
            # Basic flags
            df["is_cancelled"] = df["BookingStatus"].str.contains(
                r"CANCEL(LED)?|REVERSE(D)?", case=False, na=False
            )
            df["is_explicit_cancel"] = df["BookingStatus"].str.contains(
                "CANCEL", case=False, na=False
            )
            df["is_payment_abandon"] = df["BookingStatus"].str.contains(
                "REVERSE", case=False, na=False
            )
            df["is_repeat_customer"] = df.duplicated("CustomerName", keep=False)
            
            # Calculate lead time
            df["lead_time"] = (
                df["BookedForDate"] - df["BookingTimeStamp"].dt.normalize()
            ).dt.days
            
            # Enhanced pattern features
            df = self._add_temporal_features(df)
            df = self._add_behavioral_features(df)
            
            self._current_data = df
            logger.info(f"Successfully preprocessed {len(df)} booking records")
            
            return df
            
        except Exception as e:
            logger.error(f"Data preprocessing failed: {str(e)}")
            raise DataProcessingError(f"Failed to preprocess data: {str(e)}")
    
    def _add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based pattern features."""
        try:
            # Booking patterns
            df["booking_hour"] = df["BookingTimeStamp"].dt.hour
            df["booking_day_of_week"] = df["BookingTimeStamp"].dt.dayofweek
            df["booking_month"] = df["BookingTimeStamp"].dt.month
            df["is_weekend_booking"] = df["booking_day_of_week"].isin([5, 6])
            
            # Service patterns
            df["service_hour"] = df["BookedForDate"].dt.hour
            df["service_day_of_week"] = df["BookedForDate"].dt.dayofweek
            df["is_weekend_service"] = df["service_day_of_week"].isin([5, 6])
            
            # Seasonal patterns
            df["season"] = df["BookedForDate"].dt.month.map({
                12: 'Winter', 1: 'Winter', 2: 'Winter',
                3: 'Spring', 4: 'Spring', 5: 'Spring',
                6: 'Summer', 7: 'Summer', 8: 'Summer',
                9: 'Fall', 10: 'Fall', 11: 'Fall'
            })
            
            return df
            
        except Exception as e:
            logger.error(f"Failed to add temporal features: {str(e)}")
            raise DataProcessingError(f"Failed to add temporal features: {str(e)}")
    
    def _add_behavioral_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add customer behavior pattern features with cancellation types."""
        try:
            # Customer-level aggregations including cancellation patterns
            customer_stats = df.groupby("CustomerName").agg({
                'BookingAmount': ['sum', 'mean', 'count'],
                'is_cancelled': 'mean',
                'is_explicit_cancel': 'mean',
                'is_payment_abandon': 'mean',
                'lead_time': 'mean',
                'BookingTimeStamp': ['min', 'max']
            }).round(2)
            
            # Flatten column names
            customer_stats.columns = ['_'.join(col).strip() for col in customer_stats.columns]
            customer_stats = customer_stats.reset_index()
            
            # Calculate customer tenure and frequency
            current_date = df["BookingTimeStamp"].max()
            customer_stats['customer_tenure_days'] = (
                current_date - customer_stats['BookingTimeStamp_min']
            ).dt.days
            customer_stats['booking_frequency'] = (
                customer_stats['BookingAmount_count'] / 
                (customer_stats['customer_tenure_days'] + 1) * 30
            )
            
            # Customer behavior flags
            customer_stats['frequent_abandoner'] = customer_stats['is_payment_abandon_mean'] > 0.3
            customer_stats['deliberate_canceller'] = customer_stats['is_explicit_cancel_mean'] > 0.2
            customer_stats['payment_hesitant'] = (
                (customer_stats['is_payment_abandon_mean'] > customer_stats['is_explicit_cancel_mean']) & 
                (customer_stats['is_payment_abandon_mean'] > 0.1)
            )
            
            # Merge back to main dataframe
            df = df.merge(customer_stats, on="CustomerName", how="left")
            
            return df
            
        except Exception as e:
            logger.error(f"Failed to add behavioral features: {str(e)}")
            raise DataProcessingError(f"Failed to add behavioral features: {str(e)}")
    
    def generate_summary(self, df: pd.DataFrame) -> BookingSummary:
        """
        Generate enhanced summary with pattern insights.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            BookingSummary object with key metrics
        """
        try:
            patterns = self.analyze_booking_patterns(df)
            
            summary_data = {
                'total_bookings': len(df),
                'total_customers': df['CustomerName'].nunique(),
                'cancellation_rate': round(df['is_cancelled'].mean() * 100, 1),
                'repeat_customer_rate': round(df['is_repeat_customer'].mean() * 100, 1),
                'avg_lead_days': round(df['lead_time'].mean(), 1),
                'total_revenue': round(df['BookingAmount'].sum(), 2),
                'avg_booking_value': round(df['BookingAmount'].mean(), 2)
            }
            
            # Add pattern data
            summary_data.update({
                'patterns': patterns,
                'top_activities': df['Activity'].value_counts().head(5).to_dict(),
                'monthly_trend': df.groupby(
                    df['BookedForDate'].dt.strftime('%Y-%m')
                ).size().tail(12).to_dict()
            })
            
            # Add monthly growth metrics
            monthly_growth = self._calculate_monthly_growth(df)
            summary_data.update(monthly_growth)
            
            logger.info("Successfully generated booking summary")
            return BookingSummary(**summary_data)
            
        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            raise DataProcessingError(f"Failed to generate summary: {str(e)}")
    
    def _calculate_monthly_growth(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate monthly growth metrics by comparing current month with previous month.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            Dictionary containing monthly growth metrics
        """
        try:
            # Ensure BookedForDate is datetime
            df_copy = df.copy()
            df_copy['BookedForDate'] = pd.to_datetime(df_copy['BookedForDate'])
            
            # Get the latest month and previous month
            latest_month = df_copy['BookedForDate'].max().to_period('M')
            previous_month = latest_month - 1
            
            # Filter data for current and previous months
            current_month_data = df_copy[df_copy['BookedForDate'].dt.to_period('M') == latest_month]
            previous_month_data = df_copy[df_copy['BookedForDate'].dt.to_period('M') == previous_month]
            
            # Calculate metrics for current month
            current_metrics = {
                'total_revenue': current_month_data['BookingAmount'].sum(),
                'total_bookings': len(current_month_data),
                'avg_booking_value': current_month_data['BookingAmount'].mean() if len(current_month_data) > 0 else 0,
                'conversion_rate': (1 - current_month_data['is_cancelled'].mean()) * 100 if len(current_month_data) > 0 else 0
            }
            
            # Calculate metrics for previous month
            previous_metrics = {
                'total_revenue': previous_month_data['BookingAmount'].sum(),
                'total_bookings': len(previous_month_data),
                'avg_booking_value': previous_month_data['BookingAmount'].mean() if len(previous_month_data) > 0 else 0,
                'conversion_rate': (1 - previous_month_data['is_cancelled'].mean()) * 100 if len(previous_month_data) > 0 else 0
            }
            
            # Calculate growth percentages
            growth_metrics = {}
            for metric in ['total_revenue', 'total_bookings', 'avg_booking_value', 'conversion_rate']:
                current_val = current_metrics[metric]
                previous_val = previous_metrics[metric]
                
                if previous_val == 0:
                    # If previous month had no data, growth is 100% or 0% depending on current data
                    growth_pct = 100.0 if current_val > 0 else 0.0
                else:
                    growth_pct = ((current_val - previous_val) / previous_val) * 100
                
                growth_metrics[f'{metric}_growth'] = round(growth_pct, 1)
            
            # Add current and previous month values for reference
            growth_metrics.update({
                'current_month': str(latest_month),
                'previous_month': str(previous_month),
                'current_month_metrics': {k: round(v, 2) for k, v in current_metrics.items()},
                'previous_month_metrics': {k: round(v, 2) for k, v in previous_metrics.items()}
            })
            
            logger.info(f"Calculated monthly growth metrics for {latest_month} vs {previous_month}")
            return growth_metrics
            
        except Exception as e:
            logger.error(f"Failed to calculate monthly growth: {str(e)}")
            # Return zero growth if calculation fails
            return {
                'total_revenue_growth': 0.0,
                'total_bookings_growth': 0.0,
                'avg_booking_value_growth': 0.0,
                'conversion_rate_growth': 0.0,
                'current_month': 'N/A',
                'previous_month': 'N/A',
                'current_month_metrics': {},
                'previous_month_metrics': {}
            }
    
    def analyze_booking_patterns(self, df: pd.DataFrame) -> CustomerPatterns:
        """
        Comprehensive booking pattern analysis.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            CustomerPatterns object with pattern data
        """
        try:
            patterns = {}
            
            # Temporal patterns
            patterns['hourly_bookings'] = df.groupby('booking_hour').size().to_dict()
            patterns['daily_bookings'] = df.groupby('booking_day_of_week').size().to_dict()
            patterns['monthly_bookings'] = df.groupby('booking_month').size().to_dict()
            patterns['seasonal_bookings'] = df.groupby('season').size().to_dict()
            
            # Service preferences
            patterns['activity_popularity'] = df['Activity'].value_counts().head(10).to_dict()
            patterns['weekend_vs_weekday'] = {
                'weekend_bookings': df[df['is_weekend_service']].shape[0],
                'weekday_bookings': df[~df['is_weekend_service']].shape[0]
            }
            
            # Lead time patterns
            patterns['avg_lead_time_by_activity'] = (
                df.groupby('Activity')['lead_time'].mean().round(1).to_dict()
            )
            patterns['lead_time_distribution'] = {
                'same_day': df[df['lead_time'] <= 0].shape[0],
                '1-3_days': df[(df['lead_time'] > 0) & (df['lead_time'] <= 3)].shape[0],
                '4-7_days': df[(df['lead_time'] > 3) & (df['lead_time'] <= 7)].shape[0],
                '1-2_weeks': df[(df['lead_time'] > 7) & (df['lead_time'] <= 14)].shape[0],
                'more_than_2_weeks': df[df['lead_time'] > 14].shape[0]
            }
            
            logger.info("Successfully analyzed booking patterns")
            return CustomerPatterns(**patterns)
            
        except Exception as e:
            logger.error(f"Failed to analyze booking patterns: {str(e)}")
            raise DataProcessingError(f"Failed to analyze booking patterns: {str(e)}")
    
    def perform_rfm_analysis(self, df: pd.DataFrame) -> List[RFMCustomer]:
        """
        Enhanced RFM analysis with cancellation behavior.
        
        Args:
            df: Preprocessed booking data
            
        Returns:
            List of RFMCustomer objects
        """
        try:
            current_date = df["BookingTimeStamp"].max()
            
            # Calculate RFM metrics
            rfm = df.groupby("CustomerName").agg({
                'BookingTimeStamp': lambda x: (current_date - x.max()).days,
                'BookingAmount': ['count', 'sum'],
                'is_payment_abandon': 'mean',
                'is_explicit_cancel': 'mean'
            }).round(2)
            
            rfm.columns = [
                'Recency', 'Frequency', 'Monetary', 
                'Payment_Abandon_Rate', 'Explicit_Cancel_Rate'
            ]
            rfm = rfm.reset_index()
            
            # Create RFM scores
            rfm['R_Score'] = self._make_scores(rfm['Recency'], high_is_good=False)
            rfm['F_Score'] = self._make_scores(rfm['Frequency'], high_is_good=True)
            rfm['M_Score'] = self._make_scores(rfm['Monetary'], high_is_good=True)
            
            rfm['RFM_Score'] = (
                rfm['R_Score'].astype(str) + 
                rfm['F_Score'].astype(str) + 
                rfm['M_Score'].astype(str)
            )
            
            # Determine cancellation behavior
            rfm['cancellation_behavior'] = rfm.apply(
                lambda row: self._determine_cancellation_behavior(row), axis=1
            )
            
            # Enhanced customer segmentation
            rfm['Customer_Segment'] = rfm.apply(
                lambda row: self._categorize_rfm(
                    row['RFM_Score'], row['cancellation_behavior']
                ), axis=1
            )
            
            # Convert to RFMCustomer objects
            rfm_customers = []
            for _, row in rfm.iterrows():
                rfm_customers.append(RFMCustomer(
                    customer_name=row['CustomerName'],
                    recency=int(row['Recency']),
                    frequency=int(row['Frequency']),
                    monetary=float(row['Monetary']),
                    r_score=int(row['R_Score']),
                    f_score=int(row['F_Score']),
                    m_score=int(row['M_Score']),
                    rfm_score=str(row['RFM_Score']),
                    customer_segment=str(row['Customer_Segment']),
                    payment_abandon_rate=float(row['Payment_Abandon_Rate']),
                    explicit_cancel_rate=float(row['Explicit_Cancel_Rate'])
                ))
            
            logger.info(f"Successfully performed RFM analysis for {len(rfm_customers)} customers")
            return rfm_customers
            
        except Exception as e:
            logger.error(f"Failed to perform RFM analysis: {str(e)}")
            raise DataProcessingError(f"Failed to perform RFM analysis: {str(e)}")
    
    def _make_scores(self, series: pd.Series, high_is_good: bool = True) -> pd.Series:
        """
        Helper that converts a numeric series into 5-quantile scores (5=best, 1=worst).
        """
        base_labels = [5, 4, 3, 2, 1] if high_is_good else [1, 2, 3, 4, 5]
        
        try:
            cuts, bin_edges = pd.qcut(series, q=5, retbins=True, duplicates='drop')
            n_bins = len(bin_edges) - 1
            
            if n_bins < 2:
                return pd.Series([3] * len(series), index=series.index)
            
            labels = base_labels[:n_bins]
            return pd.qcut(series, q=n_bins, labels=labels, duplicates='drop')
            
        except Exception:
            # Fallback: simple ranking
            rank = series.rank(method='dense')
            max_rank = rank.max()
            if high_is_good:
                normalized = ((rank - 1) / (max_rank - 1) * 4 + 1).round().astype(int)
            else:
                normalized = (5 - (rank - 1) / (max_rank - 1) * 4).round().astype(int)
            
            return normalized.clip(1, 5)
    
    def _determine_cancellation_behavior(self, row: pd.Series) -> str:
        """Determine customer cancellation behavior type."""
        if row['Payment_Abandon_Rate'] > 0.3:
            return 'frequent_abandoner'
        elif row['Explicit_Cancel_Rate'] > 0.2:
            return 'deliberate_canceller'
        elif (row['Payment_Abandon_Rate'] > row['Explicit_Cancel_Rate'] and 
              row['Payment_Abandon_Rate'] > 0.1):
            return 'payment_hesitant'
        return None
    
    def _categorize_rfm(self, rfm_score: str, cancellation_behavior: str = None) -> str:
        """Enhanced RFM categorization with cancellation behavior."""
        base_segment = self._get_base_rfm_segment(rfm_score)
        
        if cancellation_behavior == 'frequent_abandoner':
            if base_segment in ['Champions', 'Loyal Customers']:
                return f"{base_segment} - Payment Hesitant"
            else:
                return f"{base_segment} - Abandoner"
        elif cancellation_behavior == 'deliberate_canceller':
            return f"{base_segment} - High Canceller"
        elif cancellation_behavior == 'payment_hesitant':
            return f"{base_segment} - Needs Payment Support"
        
        return base_segment
    
    def _get_base_rfm_segment(self, rfm_score: str) -> str:
        """Original RFM segmentation logic."""
        if rfm_score in ['555', '554', '544', '545', '454', '455', '445']:
            return 'Champions'
        elif rfm_score in ['543', '444', '435', '355', '354', '345', '344', '335']:
            return 'Loyal Customers'
        elif rfm_score in ['512', '511', '422', '421', '412', '411', '311']:
            return 'Potential Loyalists'
        elif rfm_score in ['155', '154', '144', '214', '215', '115', '114']:
            return 'New Customers'
        elif rfm_score in ['331', '341', '342', '441', '442', '431', '432']:
            return 'Promising'
        elif rfm_score in ['313', '314', '315', '415', '315', '325', '324']:
            return 'Need Attention'
        elif rfm_score in ['211', '212', '213', '214', '215', '311', '312']:
            return 'At Risk'
        elif rfm_score in ['111', '112', '121', '131', '141', '151']:
            return 'Cannot Lose Them'
        else:
            return 'Lost'

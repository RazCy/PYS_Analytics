import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

def render(api_client):
    """Enhanced page for comprehensive customer booking pattern analysis"""
    st.header("👥 Customer Booking Patterns Analytics")
    
    patterns_data = api_client.get_customer_patterns()
    if not patterns_data:
        st.warning("No pattern data available. Please upload data first.")
        return
    
    # Key Insights Summary Cards
    st.subheader("📊 Pattern Insights at a Glance")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_bookings = sum(patterns_data.get('hourly_bookings', {}).values())
        st.metric("Total Bookings", total_bookings)
    
    with col2:
        peak_hour = max(patterns_data.get('hourly_bookings', {}), 
                       key=patterns_data.get('hourly_bookings', {}).get)
        st.metric("Peak Hour", f"{peak_hour}:00")
    
    with col3:
        weekend_ratio = round(patterns_data.get('weekend_vs_weekday', {}).get('weekend_bookings', 0) / 
                             (patterns_data.get('weekend_vs_weekday', {}).get('weekday_bookings', 1) + 
                              patterns_data.get('weekend_vs_weekday', {}).get('weekend_bookings', 0)) * 100, 1)
        st.metric("Weekend Booking %", f"{weekend_ratio}%")
    
    with col4:
        most_popular = max(patterns_data.get('activity_popularity', {}), 
                          key=patterns_data.get('activity_popularity', {}).get)
        st.metric("Top Service", most_popular)
    
    # Comprehensive Charts Section
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🕐 Time Patterns", "🎯 Service Analysis", "📅 Booking Behavior", "⏰ Lead Time Analysis", "📈 Seasonal Trends"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            # Hourly patterns with enhanced visualization
            st.subheader("Hourly Booking Distribution")
            if 'hourly_bookings' in patterns_data:
                hourly = patterns_data['hourly_bookings']
                hours = [f"{int(h):02d}:00" for h in hourly.keys()]
                values = list(hourly.values())
                
                fig = px.bar(
                    x=hours, y=values,
                    title="Peak Hours Analysis",
                    labels={'x': 'Hour of Day', 'y': 'Number of Bookings'},
                    color=values,
                    color_continuous_scale='Blues'
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
                
                # Business insight
                peak_hour_bookings = max(values)
                peak_time = hours[values.index(peak_hour_bookings)]
                st.info(f"💡 **Peak Time**: {peak_time} with {peak_hour_bookings} bookings. Consider dynamic pricing during peak hours.")
        
        with col2:
            # Daily patterns with day names
            st.subheader("Weekly Booking Pattern")
            if 'daily_bookings' in patterns_data:
                daily = patterns_data['daily_bookings']
                day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                
                # Map numeric days to names
                daily_named = {}
                for day_num, bookings in daily.items():
                    if int(day_num) < len(day_names):
                        daily_named[day_names[int(day_num)]] = bookings
                
                fig = px.bar(
                    x=list(daily_named.keys()),
                    y=list(daily_named.values()),
                    title="Bookings by Day of Week",
                    labels={'x': 'Day of Week', 'y': 'Number of Bookings'},
                    color=list(daily_named.values()),
                    color_continuous_scale='Greens'
                )
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
                
                # Weekend vs Weekday insight
                if 'weekend_vs_weekday' in patterns_data:
                    weekend_data = patterns_data['weekend_vs_weekday']
                    st.info(f"💡 **Weekend Focus**: {weekend_data['weekend_bookings']} weekend vs {weekend_data['weekday_bookings']} weekday bookings. Weekend marketing could boost revenue.")
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            # Service popularity pie chart
            st.subheader("Service Popularity Distribution")
            if 'activity_popularity' in patterns_data:
                service_data = patterns_data['activity_popularity']
                
                fig = px.pie(
                    values=list(service_data.values()),
                    names=list(service_data.keys()),
                    title="Service Type Market Share",
                    hole=0.4
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Lead time analysis by activity
            st.subheader("Average Lead Time by Service")
            if 'avg_lead_time_by_activity' in patterns_data:
                lead_time_data = patterns_data['avg_lead_time_by_activity']
                
                # Filter out zero values for better visualization
                filtered_data = {k: v for k, v in lead_time_data.items() if v > 0}
                
                if filtered_data:
                    fig = px.bar(
                        x=list(filtered_data.keys()),
                        y=list(filtered_data.values()),
                        title="Planning Behavior by Service",
                        labels={'x': 'Service Type', 'y': 'Average Days in Advance'},
                        color=list(filtered_data.values()),
                        color_continuous_scale='Oranges'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Business insight for lead times
                    max_lead_service = max(filtered_data, key=filtered_data.get)
                    st.info(f"💡 **Planning Insight**: {max_lead_service} customers book {filtered_data[max_lead_service]:.1f} days ahead. Send early reminders for better conversion.")
                else:
                    st.info("Most bookings are made same-day or very short notice.")
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            # Lead time distribution
            st.subheader("Customer Booking Behavior")
            if 'lead_time_distribution' in patterns_data:
                lead_dist = patterns_data['lead_time_distribution']
                
                # Create more readable labels
                label_mapping = {
                    'same_day': 'Same Day',
                    '1-3_days': '1-3 Days',
                    '4-7_days': '4-7 Days', 
                    '1-2_weeks': '1-2 Weeks',
                    'more_than_2_weeks': '2+ Weeks'
                }
                
                readable_data = {label_mapping.get(k, k): v for k, v in lead_dist.items()}
                
                fig = px.pie(
                    values=list(readable_data.values()),
                    names=list(readable_data.keys()),
                    title="Booking Lead Time Distribution",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                st.plotly_chart(fig, use_container_width=True)
                
                same_day_pct = round(lead_dist.get('same_day', 0) / sum(lead_dist.values()) * 100, 1)
                st.warning(f"⚠️ **{same_day_pct}%** of bookings are same-day. Consider implementing advance booking incentives.")
        
        with col2:
            # Monthly trends
            st.subheader("Monthly Booking Trends")
            if 'monthly_bookings' in patterns_data:
                monthly = patterns_data['monthly_bookings']
                month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                
                monthly_named = {}
                for month_num, bookings in monthly.items():
                    if int(month_num) - 1 < len(month_names):
                        monthly_named[month_names[int(month_num) - 1]] = bookings
                
                fig = px.line(
                    x=list(monthly_named.keys()),
                    y=list(monthly_named.values()),
                    title="Monthly Booking Volume",
                    markers=True
                )
                fig.update_traces(line_color='#FF6B6B', line_width=3, marker_size=8)
                st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        # Detailed lead time analysis
        st.subheader("📊 Lead Time Deep Dive")
        
        if 'avg_lead_time_by_activity' in patterns_data and 'lead_time_distribution' in patterns_data:
            col1, col2 = st.columns(2)
            
            with col1:
                # Service-wise planning behavior
                lead_data = patterns_data['avg_lead_time_by_activity']
                services_with_planning = {k: v for k, v in lead_data.items() if v > 0}
                
                if services_with_planning:
                    st.write("**Services Requiring Advance Planning:**")
                    for service, days in sorted(services_with_planning.items(), key=lambda x: x[1], reverse=True):
                        st.write(f"• {service}: {days:.1f} days average")
                else:
                    st.info("All services are booked with short notice")
            
            with col2:
                # Booking urgency insights
                lead_dist = patterns_data['lead_time_distribution']
                urgent_bookings = lead_dist.get('same_day', 0) + lead_dist.get('1-3_days', 0)
                total_bookings = sum(lead_dist.values())
                urgency_rate = round(urgent_bookings / total_bookings * 100, 1) if total_bookings > 0 else 0
                
                st.write("**Booking Urgency Analysis:**")
                st.write(f"• Urgent bookings (≤3 days): **{urgency_rate}%**")
                st.write(f"• Planned bookings (>3 days): **{100-urgency_rate}%**")
                
                if urgency_rate > 80:
                    st.error("🚨 High urgency rate indicates potential capacity management issues")
                elif urgency_rate > 60:
                    st.warning("⚠️ Consider promoting advance bookings with discounts")
                else:
                    st.success("✅ Good balance of planned vs urgent bookings")
    
    with tab5:
        # Seasonal analysis
        st.subheader("🌅 Seasonal Booking Patterns")
        
        if 'seasonal_bookings' in patterns_data:
            seasonal = patterns_data['seasonal_bookings']
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.bar(
                    x=list(seasonal.keys()),
                    y=list(seasonal.values()),
                    title="Seasonal Distribution",
                    color=list(seasonal.values()),
                    color_continuous_scale='viridis'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.write("**Seasonal Insights:**")
                peak_season = max(seasonal, key=seasonal.get)
                peak_bookings = seasonal[peak_season]
                total_seasonal = sum(seasonal.values())
                peak_percentage = round(peak_bookings / total_seasonal * 100, 1)
                
                st.write(f"• Peak Season: **{peak_season}** ({peak_percentage}%)")
                st.write(f"• Total Seasonal Bookings: **{total_seasonal}**")
                
                if peak_percentage > 70:
                    st.info(f"💡 Strong seasonal dependency on {peak_season}. Plan marketing for off-seasons.")
    
    # Action Items Section
    st.subheader("🎯 Recommended Actions")
    
    # Generate dynamic recommendations based on data
    recommendations = []
    
    # Peak hour recommendations
    if 'hourly_bookings' in patterns_data:
        hourly = patterns_data['hourly_bookings']
        peak_hour = max(hourly, key=hourly.get)
        peak_bookings = hourly[peak_hour]
        total_hourly = sum(hourly.values())
        if peak_bookings / total_hourly > 0.4:  # If peak hour has >40% of bookings
            recommendations.append(f"🕐 Implement dynamic pricing during peak hour ({peak_hour}:00) to maximize revenue")
    
    # Service recommendations
    if 'activity_popularity' in patterns_data:
        services = patterns_data['activity_popularity']
        top_service = max(services, key=services.get)
        top_share = round(services[top_service] / sum(services.values()) * 100, 1)
        if top_share > 40:
            recommendations.append(f"🎯 {top_service} dominates ({top_share}%). Cross-sell other services to diversify")
    
    # Lead time recommendations
    if 'lead_time_distribution' in patterns_data:
        lead_dist = patterns_data['lead_time_distribution']
        same_day_pct = round(lead_dist.get('same_day', 0) / sum(lead_dist.values()) * 100, 1)
        if same_day_pct > 70:
            recommendations.append(f"⏰ {same_day_pct}% same-day bookings. Offer advance booking discounts")
    
    # Weekend recommendations
    if 'weekend_vs_weekday' in patterns_data:
        weekend_data = patterns_data['weekend_vs_weekday']
        weekend_pct = round(weekend_data['weekend_bookings'] / 
                           (weekend_data['weekend_bookings'] + weekend_data['weekday_bookings']) * 100, 1)
        if weekend_pct > 70:
            recommendations.append(f"📅 {weekend_pct}% weekend bookings. Boost weekday demand with promotions")
    
    # Display recommendations
    for i, rec in enumerate(recommendations, 1):
        st.write(f"{i}. {rec}")
    
    if not recommendations:
        st.info("Data looks balanced across all dimensions. Monitor trends for optimization opportunities.")

    # Export functionality
    st.subheader("📥 Export Data")
    if st.button("Download Pattern Analysis Report"):
        # Convert data to DataFrame for export
        export_data = {
            'Metric': [],
            'Value': [],
            'Category': []
        }
        
        # Add all metrics to export
        for category, data in patterns_data.items():
            if isinstance(data, dict):
                for key, value in data.items():
                    export_data['Metric'].append(f"{category}_{key}")
                    export_data['Value'].append(value)
                    export_data['Category'].append(category)
        
        df = pd.DataFrame(export_data)
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"booking_patterns_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
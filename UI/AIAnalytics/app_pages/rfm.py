import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from config.settings import ACTIVITY_RISK_CONFIG


def render(api_client):
    """Enhanced RFM Customer Segmentation with business insights"""
    st.header("🎯 RFM Customer Intelligence Dashboard")
    st.write("*Understanding your customers through Recency, Frequency, and Monetary analysis*")
    
    rfm_data = api_client.get_rfm_analysis()
    if not rfm_data:
        st.warning("No RFM data available. Please upload data first.")
        return
    
    # Convert to DataFrame
    rfm_df = pd.DataFrame(rfm_data)
    
    # Business Summary Cards
    st.subheader("📊 Customer Portfolio at a Glance")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_customers = len(rfm_df)
        st.metric("Total Customers", total_customers)
    
    with col2:
        avg_spend = rfm_df['monetary'].mean()
        st.metric("Avg Customer Value", f"₹{avg_spend:.0f}")
    
    with col3:
        high_value = len(rfm_df[rfm_df['m_score'] >= 4])
        st.metric("High Value Customers", f"{high_value} ({high_value/total_customers*100:.0f}%)")
    
    with col4:
        at_risk = len(rfm_df[rfm_df['r_score'] <= 2])
        st.metric("At Risk Customers", f"{at_risk} ({at_risk/total_customers*100:.0f}%)", delta_color="inverse")
    
    # Customer Segments Analysis
    st.subheader("🏷️ Customer Segments Breakdown")
    
    # Create segment summary with business explanations
    segment_info = {
        "Champions": {"emoji": "🏆", "description": "Your best customers - recent, frequent, high-spending", "action": "Reward loyalty, ask for referrals"},
        "Loyal Customers": {"emoji": "💎", "description": "Regular customers who spend well", "action": "Keep them engaged with exclusive offers"},
        "Potential Loyalists": {"emoji": "🌟", "description": "Recent customers with good potential", "action": "Nurture with targeted campaigns"},
        "New Customers": {"emoji": "🔰", "description": "Recently acquired customers", "action": "Welcome campaigns, onboarding"},
        "Promising": {"emoji": "📈", "description": "Low frequency but spent recently", "action": "Increase visit frequency with incentives"},
        "Need Attention": {"emoji": "⚠️", "description": "Below average but still active", "action": "Re-engagement campaigns needed"},
        "At Risk": {"emoji": "🚨", "description": "Haven't visited recently, might churn", "action": "Immediate win-back campaigns"},
        "Cannot Lose Them": {"emoji": "🔥", "description": "High-value customers showing signs of leaving", "action": "Personal outreach, special offers"},
        "Lost": {"emoji": "💔", "description": "Haven't visited in long time", "action": "Aggressive win-back or write-off"}
    }
    
    # Get segment distribution
    segment_counts = rfm_df['customer_segment'].value_counts()
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Segments Overview", "👥 Customer Details", "💰 Revenue Analysis", "🎯 Action Plan"])
    
    with tab1:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Segment pie chart
            fig = px.pie(
                values=segment_counts.values,
                names=segment_counts.index,
                title="Customer Segment Distribution",
                hole=0.4
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.write("### 📋 Segment Insights")
            for segment, count in segment_counts.items():
                percentage = (count / total_customers) * 100
                info = segment_info.get(segment, {"emoji": "📊", "description": "Customer segment"})
                
                with st.expander(f"{info['emoji']} {segment} - {count} customers ({percentage:.1f}%)"):
                    st.write(f"**What this means:** {info['description']}")
                    if 'action' in info:
                        st.write(f"**Recommended Action:** {info['action']}")
                    
                    # Show customers in this segment
                    segment_customers = rfm_df[rfm_df['customer_segment'] == segment]
                    if not segment_customers.empty:
                        st.write(f"**Average Stats:**")
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.metric("Avg Days Since Last Visit", f"{segment_customers['recency'].mean():.0f}")
                        with col_b:
                            st.metric("Avg Bookings", f"{segment_customers['frequency'].mean():.0f}")
                        with col_c:
                            st.metric("Avg Spent", f"₹{segment_customers['monetary'].mean():.0f}")
    
    with tab2:
        st.subheader("👥 Individual Customer Analysis")
        
        # Search and filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_customer = st.text_input("🔍 Search Customer", placeholder="Enter customer name...")
        
        with col2:
            segment_filter = st.selectbox("Filter by Segment", 
                                        options=["All"] + list(segment_counts.index))
        
        with col3:
            risk_filter = st.selectbox("Filter by Risk Level", 
                                     options=["All", "High Risk (R≤2)", "Safe (R≥3)"])
        
        # Apply filters
        filtered_df = rfm_df.copy()
        
        if search_customer:
            filtered_df = filtered_df[filtered_df['customer_name'].str.contains(search_customer, case=False, na=False)]
        
        if segment_filter != "All":
            filtered_df = filtered_df[filtered_df['customer_segment'] == segment_filter]
        
        if risk_filter == "High Risk (R≤2)":
            filtered_df = filtered_df[filtered_df['r_score'] <= 2]
        elif risk_filter == "Safe (R≥3)":
            filtered_df = filtered_df[filtered_df['r_score'] >= 3]
        
        # Enhanced customer table with business interpretations
        st.write(f"**Showing {len(filtered_df)} customers**")
        
        # Add interpretive columns
        filtered_df_display = filtered_df.copy()
        #filtered_df_display['Activity'] = filtered_df_display['Activity']
        filtered_df_display['Last Visit'] = filtered_df_display['recency'].apply(
            lambda x: "Today" if x == 0 else f"{x} days ago"
        )
        filtered_df_display['Visit Pattern'] = filtered_df_display['frequency'].apply(
            lambda x: "Very Frequent" if x >= 20 else "Regular" if x >= 10 else "Occasional" if x >= 5 else "Rare"
        )
        filtered_df_display['Spending Level'] = filtered_df_display['monetary'].apply(
            lambda x: "High Spender" if x >= 5000 else "Medium Spender" if x >= 3000 else "Low Spender"
        )
        filtered_df_display['Risk Level'] = filtered_df_display.apply(calculate_risk_level, axis=1)
        
        # Display enhanced table
        display_cols = ['customer_name', 'customer_segment', 'Last Visit', 'Visit Pattern', 
                       'Spending Level', 'Risk Level', 'monetary', 'frequency', 'rfm_score']
        st.dataframe(filtered_df_display[display_cols], use_container_width=True)
        
        # Customer spotlight
        if not filtered_df.empty:
            st.subheader("🎯 Customer Spotlight")
            
            # Highest value customer
            top_customer = filtered_df.loc[filtered_df['monetary'].idxmax()]
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"""
                **💰 Highest Value Customer:**
                - **Name:** {top_customer['customer_name']}
                - **Segment:** {top_customer['customer_segment']}
                - **Total Spent:** ₹{top_customer['monetary']:.0f}
                - **Bookings:** {top_customer['frequency']} times
                - **Last Visit:** {top_customer['recency']} days ago
                """)
            
            # Most at-risk valuable customer
            at_risk_valuable = filtered_df[
                (filtered_df['r_score'] <= 2) & (filtered_df['monetary'] >= 100)
            ]
            
            if not at_risk_valuable.empty:
                risk_customer = at_risk_valuable.loc[at_risk_valuable['monetary'].idxmax()]
                with col2:
                    st.warning(f"""
                    **🚨 At-Risk Valuable Customer:**
                    - **Name:** {risk_customer['customer_name']}
                    - **Segment:** {risk_customer['customer_segment']}
                    - **Total Spent:** ₹{risk_customer['monetary']:.0f}
                    - **Last Visit:** {risk_customer['recency']} days ago
                    - **Action:** Immediate personal outreach required!
                    """)
    
    with tab3:
        st.subheader("💰 Revenue Analysis by Segments")
        
        # Revenue contribution by segment
        segment_revenue = rfm_df.groupby('customer_segment').agg({
            'monetary': ['sum', 'mean', 'count']
        }).round(2)
        segment_revenue.columns = ['Total Revenue', 'Avg Revenue', 'Customer Count']
        segment_revenue = segment_revenue.reset_index()
        segment_revenue['Revenue %'] = (segment_revenue['Total Revenue'] / segment_revenue['Total Revenue'].sum() * 100).round(1)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Revenue contribution chart
            fig = px.bar(
                segment_revenue,
                x='customer_segment',
                y='Total Revenue',
                title='Revenue Contribution by Segment',
                color='Total Revenue',
                color_continuous_scale='Blues'
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Average customer value by segment
            fig = px.bar(
                segment_revenue,
                x='customer_segment',
                y='Avg Revenue',
                title='Average Customer Value by Segment',
                color='Avg Revenue',
                color_continuous_scale='Greens'
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        # Revenue insights table
        st.write("### 📊 Revenue Breakdown")
        st.dataframe(segment_revenue, use_container_width=True)
        
        # Key insights
        top_revenue_segment = segment_revenue.loc[segment_revenue['Total Revenue'].idxmax()]
        highest_avg_segment = segment_revenue.loc[segment_revenue['Avg Revenue'].idxmax()]
        
        st.info(f"""
        **💡 Revenue Insights:**
        - **Top Revenue Generator:** {top_revenue_segment['customer_segment']} (₹{top_revenue_segment['Total Revenue']:.0f} - {top_revenue_segment['Revenue %']:.1f}%)
        - **Highest Average Spender:** {highest_avg_segment['customer_segment']} (₹{highest_avg_segment['Avg Revenue']:.0f} per customer)
        - **Total Portfolio Value:** ₹{segment_revenue['Total Revenue'].sum():.0f}
        """)
    
    with tab4:
        st.subheader("🎯 Actionable Business Strategies")
        
        # Generate specific action items based on data
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("### 🚨 Immediate Actions Required")
            
            # High-risk valuable customers
            cannot_lose = rfm_df[rfm_df['customer_segment'] == 'Cannot Lose Them']
            if not cannot_lose.empty:
                st.error(f"""
                **🔥 URGENT - Cannot Lose Customers ({len(cannot_lose)})**
                These high-value customers are at risk of leaving:
                """)
                for _, customer in cannot_lose.iterrows():
                    st.write(f"• {customer['customer_name']} - ₹{customer['monetary']:.0f} value, {customer['recency']} days absent")
                st.write("**Action:** Personal call/visit, exclusive offers, VIP treatment")
            
            # At-risk customers
            at_risk = rfm_df[rfm_df['customer_segment'] == 'At Risk']
            if not at_risk.empty:
                st.warning(f"""
                **⚠️ At Risk Customers ({len(at_risk)})**
                Regular customers showing warning signs.
                **Action:** Win-back campaigns, special discounts
                """)
            
            # Lost customers
            lost = rfm_df[rfm_df['customer_segment'] == 'Lost']
            if not lost.empty:
                st.info(f"""
                **💔 Lost Customers ({len(lost)})**
                **Action:** Final win-back attempt or remove from active marketing
                """)
        
        with col2:
            st.write("### 📈 Growth Opportunities")
            
            # Potential loyalists
            potential = rfm_df[rfm_df['customer_segment'] == 'Potential Loyalists']
            if not potential.empty:
                st.success(f"""
                **🌟 Potential Loyalists ({len(potential)})**
                Recent customers with growth potential.
                **Action:** Loyalty program enrollment, frequency incentives
                """)
            
            # Promising customers
            promising = rfm_df[rfm_df['customer_segment'] == 'Promising']
            if not promising.empty:
                st.success(f"""
                **📈 Promising Customers ({len(promising)})**
                Low frequency but recent engagement.
                **Action:** Visit frequency campaigns, package deals
                """)
            
            # Champions for referrals
            champions = rfm_df[rfm_df['customer_segment'] == 'Champions']
            if not champions.empty:
                st.success(f"""
                **🏆 Champions ({len(champions)})**
                Your best advocates.
                **Action:** Referral programs, testimonials, VIP events
                """)
        
        # Campaign recommendations
        st.write("### 📧 Recommended Marketing Campaigns")
        
        campaign_col1, campaign_col2, campaign_col3 = st.columns(3)
        
        with campaign_col1:
            st.write("**🎯 Retention Campaign**")
            retention_targets = len(rfm_df[rfm_df['r_score'] <= 2])
            st.write(f"Target: {retention_targets} at-risk customers")
            st.write("Message: 'We miss you!' + discount")
            st.write("Timeline: This week")
        
        with campaign_col2:
            st.write("**💎 Loyalty Boost Campaign**") 
            loyalty_targets = len(rfm_df[rfm_df['f_score'] <= 3])
            st.write(f"Target: {loyalty_targets} infrequent visitors")
            st.write("Message: Package deals, punch cards")
            st.write("Timeline: Next 2 weeks")
        
        with campaign_col3:
            st.write("**🏆 VIP Treatment Campaign**")
            vip_targets = len(rfm_df[rfm_df['m_score'] >= 4])
            st.write(f"Target: {vip_targets} high-value customers")
            st.write("Message: Exclusive perks, early access")
            st.write("Timeline: Ongoing")
    
    # RFM Scoring Explanation
    with st.expander("❓ How to Read RFM Scores"):
        st.write("""
        **RFM Score Breakdown (Scale 1-5, where 5 is best):**
        
        **R - Recency Score:**
        - 5: Visited today or very recently (best)
        - 1: Haven't visited in a long time (worst)
        
        **F - Frequency Score:**
        - 5: Very frequent visitor (best)
        - 1: Rare visitor (worst)
        
        **M - Monetary Score:**
        - 5: High spender (best)
        - 1: Low spender (worst)
        
        **Example:** RFM Score "512" means:
        - R=5: Recent customer (great!)
        - F=1: Infrequent visitor (opportunity to improve)
        - M=2: Low spender (room for upselling)
        """)
    
    # Export functionality
    st.subheader("📥 Export Customer Data")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Download RFM Analysis"):
            csv = rfm_df.to_csv(index=False)
            st.download_button(
                label="Download Full Analysis",
                data=csv,
                file_name=f"rfm_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("🎯 Download Action List"):
            # Create action-focused export
            action_df = rfm_df[['customer_name', 'customer_segment', 'recency', 'frequency', 'monetary']].copy()
            action_df['Recommended_Action'] = action_df['customer_segment'].map({
                'Champions': 'Reward & Referral Program',
                'Loyal Customers': 'Maintain Engagement',
                'Potential Loyalists': 'Nurture Campaign',
                'Cannot Lose Them': 'URGENT: Personal Outreach',
                'At Risk': 'Win-back Campaign',
                'Lost': 'Final Win-back or Remove',
                'Promising': 'Frequency Incentives',
                'New Customers': 'Welcome Campaign'
            })
            
            action_csv = action_df.to_csv(index=False)
            st.download_button(
                label="Download Action Plan",
                data=action_csv,
                file_name=f"customer_action_plan_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    # Enhanced Risk Level calculation that considers both recency and customer segment
def calculate_risk_level(row):
    """Enhanced risk level calculation with payment behavior consideration"""
    recency_days = row['recency']
    r_score = row['r_score']
    customer_segment = row.get('customer_segment', '')
    frequency = row.get('frequency', 0)
    monetary = row.get('monetary', 0)
    activity = row.get('Activity', 'Unknown')
   # Get activity-specific thresholds (default to Badminton if unknown)
    config = ACTIVITY_RISK_CONFIG.get(activity, ACTIVITY_RISK_CONFIG['Badminton'])

    # Payment behavior analysis
    payment_related_segments = ['Needs Payment Support', 'Payment Hesitant', 'Abandoner']
    has_payment_issues = any(payment_term in str(customer_segment) for payment_term in payment_related_segments)

    # Customer value assessment
    is_high_value = monetary >= config['high_value_threshold']
    is_frequent_user = frequency >= config['min_frequency']

    # Multi-factor risk scoring
    risk_factors = []

    # 1. RECENCY RISK (Activity-specific)
    if recency_days > config['critical_recency']:
        risk_factors.append(('recency_critical', 4))
    elif recency_days > config['warning_recency']:
        risk_factors.append(('recency_warning', 3))
    elif recency_days > config['watch_recency']:
        risk_factors.append(('recency_watch', 2))
    else:
        risk_factors.append(('recency_good', 0))

    # 2. FREQUENCY RISK (Activity-specific)
    if frequency < config['min_frequency'] * 0.3:
        risk_factors.append(('frequency_critical', 3))
    elif frequency < config['min_frequency'] * 0.6:
        risk_factors.append(('frequency_warning', 2))
    elif frequency < config['min_frequency']:
        risk_factors.append(('frequency_watch', 1))
    else:
        risk_factors.append(('frequency_good', 0))

    # 3. SEGMENT-BASED RISK
    if 'Lost' in str(customer_segment) and not has_payment_issues:
        risk_factors.append(('segment_lost', 4))
    elif 'At Risk' in str(customer_segment):
        risk_factors.append(('segment_atrisk', 3))
    elif has_payment_issues:
        # Payment issues are different from churn risk
        if recency_days <= 14 and is_frequent_user:
            risk_factors.append(('payment_support', 1))  # Not churn risk
        else:
            risk_factors.append(('payment_inactive', 3))  # Payment + inactive = concerning
    else:
        risk_factors.append(('segment_good', 0))

    # 4. VALUE-BASED RISK ADJUSTMENT
    if is_high_value:
        risk_factors.append(('high_value_protection', -1))  # Reduce risk score for high-value customers

    # 5. R_SCORE VALIDATION
    if r_score <= 1:
        risk_factors.append(('r_score_critical', 2))
    elif r_score <= 2:
        risk_factors.append(('r_score_warning', 1))

    # Calculate composite risk score
    total_risk_score = sum(score for _, score in risk_factors)
    activity_weight = config['activity_weight']
    weighted_risk_score = total_risk_score * (1 + activity_weight)

    # SPECIAL CASE HANDLING

    # Payment support customers (recent but with payment issues)
    if has_payment_issues and recency_days <= 7:
        return "🟡 Recent - Needs Payment Help"

    # Payment support customers (frequent but with payment issues)
    if has_payment_issues and recency_days <= 30 and is_frequent_user:
        return "🟠 Payment Support Needed"

    # High-value customers with mild concerns
    if is_high_value and 3 <= weighted_risk_score <= 5 and recency_days <= config['warning_recency']:
        return "🟠 Watch - High Value Customer"

    # Activity-specific scenarios
    if activity == 'Badminton':
        # Badminton players should visit 2-3 times per week
        if recency_days > 21 or frequency < 6:  # Less than 6 visits total
            if is_high_value:
                return "🔴 High Risk - Inactive Badminton Player (High Value)"
            else:
                return "🔴 High Risk - Inactive Badminton Player"
        elif recency_days > 14:
            return "🟡 Medium Risk - Badminton Player Absent 2+ Weeks"
        elif recency_days > 7:
            return "🟠 Watch - Badminton Player Missed Week"

    # FINAL RISK DETERMINATION based on composite score
    if weighted_risk_score >= 8:
        return "🔴 Critical Risk"
    elif weighted_risk_score >= 6:
        return "🔴 High Risk"
    elif weighted_risk_score >= 4:
        return "🟡 Medium Risk"
    elif weighted_risk_score >= 2:
        return "🟠 Watch"
    else:
        return "🟢 Safe"

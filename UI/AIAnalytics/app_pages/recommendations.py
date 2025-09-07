"""
Enhanced AI Recommendations page with comprehensive vendor insights
"""
import streamlit as st
import json
from datetime import datetime
from components.metrics import priority_alert, insight_card
from components.charts import render_chart_with_insights
from utils.formatting import format_business_hours, categorize_time_periods

def render(api_client):
    """Render enhanced recommendations page"""
    st.header("🎯 AI-Powered Business Recommendations")
    st.write("*Transform your booking data into actionable business strategies*")
    
    # Generate recommendations
    col1, col2 = st.columns([3, 1])
    with col1:
        generate_button = st.button("🔄 Generate Smart Recommendations", type="primary")
    with col2:
        auto_refresh = st.checkbox("🔄 Auto-refresh", value=False)
    
    if generate_button or auto_refresh:
        with st.spinner("🤖 AI analyzing your business data..."):
            recommendations_data = api_client.get_recommendations()
        
        if recommendations_data and ('prioritized_recommendations' in recommendations_data or 'recommendations_by_category' in recommendations_data):
            _render_recommendations_content(recommendations_data)
        else:
            _render_error_state()

def _render_recommendations_content(recs):
    """Render the main recommendations content"""
    # Business Health Overview
    _render_business_health_dashboard(recs.get('summary', {}))
    
    # Priority Actions
    _render_priority_actions(recs.get('prioritized_recommendations', []))
    
    # Detailed Analysis Tabs
    _render_detailed_analysis_tabs(recs.get('recommendations_by_category', {}))
    
    # Implementation Roadmap
    _render_implementation_roadmap(recs.get('implementation_roadmap', {}))
    
    # Export Options
    _render_export_options(recs)

def _render_business_health_dashboard(summary):
    """Render business health dashboard"""
    st.subheader("📊 Business Health Dashboard")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    metrics = [
        ("Total Insights", summary.get('total_recommendations', 0), "📈"),
        ("Critical Issues", summary.get('critical_issues', 0), "🚨"),
        ("High Priority", summary.get('high_priority_items', 0), "⚠️"),
        ("Growth Opportunities", summary.get('growth_opportunities', 0), "📈"),
        ("Quick Wins", summary.get('quick_wins', 0), "⚡")
    ]
    
    for i, (title, value, emoji) in enumerate(metrics):
        with [col1, col2, col3, col4, col5][i]:
            st.metric(f"{emoji} {title}", value)
    
    # Revenue impact
    revenue_impact = summary.get('estimated_revenue_impact', 0)
    if revenue_impact > 0:
        st.success(f"💰 **Potential Revenue Boost**: ₹{revenue_impact:,.0f}")

def _render_priority_actions(top_actions):
    """Render priority actions section"""
    st.subheader("🔥 Priority Actions for Maximum Impact")
    
    if not top_actions:
        st.success("🎉 Excellent! No immediate actions required.")
        return
    
    for i, action in enumerate(top_actions, 1):
        if "Low utilization during" in action.get('issue', ''):
            _render_enhanced_utilization_recommendation(action, i)
        else:
            _render_standard_recommendation(action, i)

def _render_enhanced_utilization_recommendation(action, action_number):
    """Enhanced display for low utilization recommendations"""
    import re
    
    # Extract hours from the issue
    hour_pattern = r'\[([0-9, ]+)\]'
    issue_text = action.get('issue', '')
    hours_match = re.search(hour_pattern, issue_text)
    
    if not hours_match:
        _render_standard_recommendation(action, action_number)
        return
    
    # Parse hours
    hour_string = hours_match.group(1)
    low_utilization_hours = [int(x.strip()) for x in hour_string.split(',')]
    
    # Convert to business-friendly format
    readable_hours = format_business_hours(low_utilization_hours)
    time_periods = categorize_time_periods(low_utilization_hours)
    
    # Enhanced display
    with st.container():
        st.markdown(f"""
        <div style="
            padding: 1.5rem; 
            border-left: 6px solid #00cc88; 
            background: linear-gradient(90deg, rgba(0,204,136,0.08) 0%, rgba(0,204,136,0.03) 100%);
            margin: 1rem 0; 
            border-radius: 0.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h3 style="margin: 0; color: #00cc88;">
                    📈 Action #{action_number}: Optimize Off-Peak Hours for Revenue Growth
                </h3>
                <span style="
                    background: #00cc88; 
                    color: white; 
                    padding: 0.3rem 0.8rem; 
                    border-radius: 1rem; 
                    font-size: 0.8rem; 
                    font-weight: bold;
                ">
                    GROWTH OPPORTUNITY
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Business explanation
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.write("**🎯 What You Need to Do:**")
            st.write("Launch 'Happy Hours' promotion with 20% discount during quiet periods")
            
            st.write("**📊 Affected Time Periods:**")
            for period_info in time_periods:
                period_hours = period_info['readable_hours']
                st.write(f"• **{period_info['period']}**: {', '.join(period_hours)}")
        
        with col2:
            st.write("**💡 Recommended Strategy:**")
            st.write("Launch 'Happy Hours' promotion with 20% discount for these quiet periods:")
            
            st.write("**🕐 Specific Time Slots:**")
            for hour in readable_hours:
                st.write(f"• {hour}")
            
            st.write("**🎁 Promotion Ideas:**")
            st.write("• 'Early Bird Special' (5-6 AM)")
            st.write("• 'Midnight Fitness' deals (12-4 AM)")
            st.write("• 'Dawn Warriors' packages")
        
        with col3:
            st.write("**⏰ Timeline:**")
            st.warning("📅 2 weeks")
            
            st.write("**💰 Revenue Potential:**")
            st.success(f"Fill {len(low_utilization_hours)} time slots daily")
        
        # Expandable details
        with st.expander("🔍 Detailed Implementation Guide"):
            _render_utilization_details(low_utilization_hours, action_number)
        
        st.divider()

def _render_utilization_details(hours, action_number):
    """Render detailed utilization implementation guide"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**🕐 Specific Time Slots:**")
        readable_hours = format_business_hours(hours)
        for hour in readable_hours:
            st.write(f"• {hour}")
    
    with col2:
        st.write("**📈 Implementation Steps:**")
        steps = [
            "📱 Update booking system pricing",
            "📢 Create targeted marketing campaigns", 
            "👥 Identify and target customer segments",
            "📊 Track booking increases and ROI"
        ]
        for step in steps:
            st.write(f"• {step}")
    
    # ROI Calculator
    st.write("**💰 Revenue Impact Calculator:**")
    calc_col1, calc_col2, calc_col3 = st.columns(3)
    
    with calc_col1:
        avg_booking = st.number_input(
            "Avg booking value (₹)", 
            value=100, min_value=50, 
            key=f"booking_calc_{action_number}"
        )
    
    with calc_col2:
        new_bookings = st.number_input(
            "Expected new daily bookings", 
            value=3, min_value=1, 
            key=f"new_bookings_{action_number}"
        )
    
    with calc_col3:
        discount = st.selectbox(
            "Discount %", 
            [15, 20, 25], 
            index=1, 
            key=f"discount_{action_number}"
        )
    
    # Calculate potential revenue
    discounted_price = avg_booking * (1 - discount / 100)
    daily_revenue = new_bookings * discounted_price  
    monthly_revenue = daily_revenue * 30
    
    st.success(f"**💰 Potential Monthly Revenue Increase: ₹{monthly_revenue:,.0f}**")

def _render_standard_recommendation(action, action_number):
    """Render standard recommendation format"""
    priority_config = {
        'critical': {'color': '#ff4b4b', 'emoji': '🚨', 'badge': 'CRITICAL'},
        'high_priority': {'color': '#ff8c00', 'emoji': '⚠️', 'badge': 'HIGH PRIORITY'},
        'opportunities': {'color': '#00cc88', 'emoji': '📈', 'badge': 'OPPORTUNITY'},
        'operational': {'color': '#0066cc', 'emoji': '⚙️', 'badge': 'OPERATIONAL'},
        'strategic': {'color': '#8a2be2', 'emoji': '🎯', 'badge': 'STRATEGIC'}
    }
    
    category = action.get('priority_category', 'operational')
    config = priority_config.get(category, priority_config['operational'])
    
    with st.container():
        st.markdown(f"""
        <div style="
            padding: 1.5rem; 
            border-left: 6px solid {config['color']}; 
            background: linear-gradient(90deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
            margin: 1rem 0; 
            border-radius: 0.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h3 style="margin: 0; color: {config['color']};">
                    {config['emoji']} Action #{action_number}: {action.get('issue', 'Business Optimization')}
                </h3>
                <span style="
                    background: {config['color']}; 
                    color: white; 
                    padding: 0.3rem 0.8rem; 
                    border-radius: 1rem; 
                    font-size: 0.8rem; 
                    font-weight: bold;
                ">
                    {config['badge']}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.write("**🎯 What You Need to Do:**")
            st.write(action.get('action', 'Action details not available'))
        
        with col2:
            st.write("**💡 Business Impact:**")
            st.write(action.get('impact', 'Impact assessment pending'))
        
        with col3:
            st.write("**⏰ Timeline:**")
            timeline = action.get('timeline', 'TBD')
            
            if any(word in timeline.lower() for word in ['immediate', 'week', 'urgent']):
                st.error(f"🔥 {timeline}")
            elif 'month' in timeline.lower():
                st.warning(f"📅 {timeline}")
            else:
                st.info(f"📆 {timeline}")
        
        st.divider()

def _render_detailed_analysis_tabs(recommendations_by_category):
    """Render detailed analysis in tabs"""
    # Filter categories with recommendations
    active_categories = [(cat, items) for cat, items in recommendations_by_category.items() if items]
    
    if not active_categories:
        st.success("🌟 Outstanding! Your business is performing optimally.")
        return
    
    st.subheader("📋 Detailed Business Analysis")
    
    # Create tabs
    tab_configs = {
        'critical': '🚨 Critical Issues',
        'high_priority': '⚠️ High Priority',
        'opportunities': '📈 Growth Opportunities', 
        'operational': '⚙️ Operations',
        'strategic': '🎯 Strategic Planning'
    }
    
    tab_names = [f"{tab_configs.get(cat, cat.title())} ({len(items)})" 
                 for cat, items in active_categories]
    
    tabs = st.tabs(tab_names)
    
    for tab, (category, items) in zip(tabs, active_categories):
        with tab:
            _render_category_details(category, items)

def _render_category_details(category, items):
    """Render details for a specific category"""
    category_emoji = {
        'critical': '🚨',
        'high_priority': '⚠️', 
        'opportunities': '📈',
        'operational': '⚙️',
        'strategic': '🎯'
    }.get(category, '📋')
    
    st.write(f"### {category_emoji} {category.replace('_', ' ').title()} Analysis")
    
    # Category descriptions
    descriptions = {
        'critical': "Issues requiring immediate attention to prevent revenue loss.",
        'high_priority': "Important improvements for the next few weeks.",
        'opportunities': "Growth strategies to increase revenue and expand business.",
        'operational': "Day-to-day optimizations for better efficiency.",
        'strategic': "Long-term planning for sustainable growth."
    }
    
    if category in descriptions:
        st.info(f"💡 {descriptions[category]}")
    
    # Display recommendations
    for i, item in enumerate(items, 1):
        with st.expander(f"Recommendation {i}: {item.get('issue', 'Business Issue')}", 
                        expanded=(category=='critical')):
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write("**📋 Issue Identified:**")
                st.write(f"*{item.get('issue', 'Issue not specified')}*")
                
                st.write("**🎯 Recommended Solution:**")
                st.write(item.get('action', 'Action not specified'))
                
                st.write("**💎 Expected Business Impact:**")
                st.write(item.get('impact', 'Impact assessment pending'))
            
            with col2:
                timeline = item.get('timeline', 'TBD')
                st.write("**⏱️ Timeline:**")
                
                if 'week' in timeline.lower() or 'immediate' in timeline.lower():
                    st.error(f"🔥 {timeline}")
                    st.write("**🚨 Urgency: HIGH**")
                elif 'month' in timeline.lower():
                    st.warning(f"📅 {timeline}")
                    st.write("**📅 Plan ahead**")
                else:
                    st.info(f"📆 {timeline}")
                    st.write("**🎯 Strategic**")

def _render_implementation_roadmap(roadmap):
    """Render implementation roadmap"""
    if not any(roadmap.values()):
        st.info("📅 Your business is running smoothly! No timeline actions needed.")
        return
    
    st.subheader("🗺️ Your Implementation Roadmap")
    st.write("*Follow this timeline to systematically improve your business*")
    
    # Timeline tabs
    timeline_configs = [
        ("week_1", "📅 This Week", "🔥", "Start immediately for quick impact"),
        ("weeks_2_4", "📆 Weeks 2-4", "⚡", "Plan and execute within the month"),
        ("month_2_3", "🗓️ Months 2-3", "📈", "Strategic improvements for growth"),
        ("quarter_2_plus", "📊 Long-term", "🎯", "Future competitive advantage")
    ]
    
    tab_names = [f"{emoji} {title} ({len(roadmap.get(period, []))})" 
                 for period, title, emoji, _ in timeline_configs]
    
    tabs = st.tabs(tab_names)
    
    for tab, (period, title, emoji, description) in zip(tabs, timeline_configs):
        with tab:
            st.write(f"### {emoji} {title}")
            st.info(description)
            
            period_items = roadmap.get(period, [])
            
            if period_items:
                for i, item in enumerate(period_items, 1):
                    _render_roadmap_item(item, i, period)
            else:
                st.success("✅ No actions scheduled. You're ahead of the curve!")

def _render_roadmap_item(item, item_number, period):
    """Render individual roadmap item"""
    with st.container():
        border_color = {
            'week_1': '#ff4444',
            'weeks_2_4': '#ffaa00', 
            'month_2_3': '#0088cc',
            'quarter_2_plus': '#8a2be2'
        }.get(period, '#0088cc')
        
        st.markdown(f"""
        <div style="
            background: #f8f9fa; 
            padding: 1rem; 
            margin: 0.5rem 0; 
            border-radius: 0.5rem;
            border-left: 4px solid {border_color};
        ">
            <h4 style="margin: 0 0 0.5rem 0;">Action {item_number}: {item.get('issue', 'Business Action')}</h4>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("**🎯 Action Plan:**")
            st.write(item.get('action', 'Action details'))
            
            st.write("**🎁 Benefits:**")
            st.write(item.get('impact', 'Impact details'))
        
        with col2:
            priority = item.get('priority_category', 'general').replace('_', ' ').title()
            priority_colors = {
                'Critical': '🔴',
                'High Priority': '🟠',
                'Opportunities': '🟡',
                'Operational': '🔵',
                'Strategic': '🟣'
            }
            
            st.write("**📊 Category:**")
            st.write(f"{priority_colors.get(priority, '⚪')} {priority}")
            
            urgency_messages = {
                'week_1': ("⚡ **START NOW!**", "error"),
                'weeks_2_4': ("📅 **Plan This Month**", "warning"),
                'month_2_3': ("📆 **Future Planning**", "info"),
                'quarter_2_plus': ("🎯 **Strategic Initiative**", "info")
            }
            
            message, msg_type = urgency_messages.get(period, ("📆 **Plan Ahead**", "info"))
            getattr(st, msg_type)(message)
        
        st.divider()

def _render_export_options(recs):
    """Render export and action options"""
    st.subheader("📤 Export Reports & Take Action")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Executive summary
    with col1:
        executive_summary = {
            "report_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "business_health": recs.get('summary', {}),
            "top_priorities": recs.get('top_3_actions', [])[:3],
            "ai_recommendation": "Focus on immediate actions first, then systematic implementation."
        }
        
        st.download_button(
            label="📊 Executive Report", 
            data=json.dumps(executive_summary, indent=2),
            file_name=f"executive_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            help="Summary for business owners and managers"
        )
    
    # Action plan
    with col2:
        action_plan = {
            "implementation_guide": recs.get('implementation_roadmap', {}),
            "detailed_actions": recs.get('prioritized_recommendations', []),
            "success_metrics": "Track revenue, customer satisfaction, operational efficiency"
        }
        
        st.download_button(
            label="📋 Action Plan",
            data=json.dumps(action_plan, indent=2), 
            file_name=f"action_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            help="Detailed implementation guide"
        )
    
    # Technical report
    with col3:
        st.download_button(
            label="📄 Technical Report",
            data=json.dumps(recs, indent=2),
            file_name=f"ai_recommendations_{datetime.now().strftime('%Y%m%d_%H%M')}.json", 
            mime="application/json",
            help="Complete AI analysis with technical details"
        )
    
    # Quick checklist
    with col4:
        checklist = {
            "immediate_todos": [item.get('action', '') for item in recs.get('implementation_roadmap', {}).get('week_1', [])],
            "this_month": [item.get('action', '') for item in recs.get('implementation_roadmap', {}).get('weeks_2_4', [])],
            "success_indicators": [
                "Increased booking volume",
                "Higher customer retention", 
                "Improved operational efficiency",
                "Enhanced revenue per customer"
            ]
        }
        
        st.download_button(
            label="✅ Quick Checklist",
            data=json.dumps(checklist, indent=2),
            file_name=f"action_checklist_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json", 
            help="Quick reference for daily operations"
        )

def _render_error_state():
    """Render error state with troubleshooting"""
    st.error("❌ Unable to generate recommendations. Please check your data and try again.")
    
    with st.expander("🔧 Troubleshooting Guide"):
        st.write("""
        ### Common Issues & Solutions
        
        **🔍 No Data Available**
        - Ensure booking data is uploaded correctly
        - Check file format is supported (CSV, Excel)
        - Verify required columns are present
        
        **📊 Insufficient Data Volume** 
        - Need minimum 50+ bookings for analysis
        - More data = more accurate recommendations
        - Consider longer time periods
        
        **🔌 Connection Issues**
        - Refresh page and try again
        - Check internet connection
        - Clear browser cache if needed
        
        **📋 Missing Data Fields**
        - Include: dates, customer info, booking values
        - Add missing columns for enhanced analysis
        - Contact support for data structure help
        """)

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
    """Enhanced ML Recommendations page with comprehensive vendor insights"""
    st.header("🎯 AI-Powered Business Recommendations")
    st.write("*Transform your booking data into actionable business strategies*")
    
    # Add refresh interval option
    col1, col2 = st.columns([3, 1])
    with col1:
        generate_button = st.button("🔄 Generate Smart Recommendations", type="primary")
    with col2:
        auto_refresh = st.checkbox("🔄 Auto-refresh (30s)", value=False)
    
    if generate_button or auto_refresh:
        with st.spinner("🤖 AI is analyzing your business data and generating personalized recommendations..."):
            recommendations_data = api_client.get_recommendations()
        
        if recommendations_data and ('prioritized_recommendations' in recommendations_data or 'recommendations_by_category' in recommendations_data):
            recs = recommendations_data
            
            # === BUSINESS HEALTH OVERVIEW ===
            st.subheader("📊 Business Health Dashboard")
            
            summary = recs.get('summary', {})
            
            # Create metrics with visual indicators
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                total_recs = summary.get('total_recommendations', 0)
                st.metric(
                    "Total Insights", 
                    total_recs,
                    delta=f"{'📈' if total_recs > 0 else '✅'} Analysis Complete"
                )
            
            with col2:
                critical = summary.get('critical_issues', 0)
                if critical > 0:
                    st.metric("🚨 Critical Issues", critical, delta="Immediate Action Required", delta_color="inverse")
                else:
                    st.metric("🚨 Critical Issues", 0, delta="All Clear ✅", delta_color="normal")
            
            with col3:
                high_priority = summary.get('high_priority_items', 0)
                if high_priority > 0:
                    st.metric("⚠️ High Priority", high_priority, delta="Action Needed", delta_color="inverse")
                else:
                    st.metric("⚠️ High Priority", 0, delta="Good Status 👍", delta_color="normal")
            
            with col4:
                opportunities = summary.get('growth_opportunities', 0)
                st.metric(
                    "📈 Growth Opportunities", 
                    opportunities,
                    delta=f"{'Revenue Potential' if opportunities > 0 else 'Optimized'}"
                )
            
            with col5:
                quick_wins = summary.get('quick_wins', 0)
                st.metric(
                    "⚡ Quick Wins", 
                    quick_wins,
                    delta=f"{'Fast Implementation' if quick_wins > 0 else 'Strategic Focus'}"
                )
            
            # Revenue impact highlight
            revenue_impact = summary.get('estimated_revenue_impact', 0)
            if revenue_impact > 0:
                st.success(f"💰 **Potential Revenue Boost**: ₹{revenue_impact:,.0f} by implementing these AI recommendations")
            else:
                st.info("📊 Your business appears well-optimized! Focus on the strategic recommendations for continued growth.")
            
            # === URGENT ACTIONS ALERT ===
            top_actions = recs.get('prioritized_recommendations', [])
            if any(action.get('priority_category') == 'critical' for action in top_actions):
                st.error("🚨 **URGENT**: Critical business issues detected that require immediate attention!")
            
            # === PRIORITY ACTIONS SECTION ===
            st.subheader("🔥 Priority Actions for Maximum Impact")
            
            if top_actions:
                for i, action in enumerate(top_actions, 1):
                    # Check if this is the low utilization recommendation
                    if "Low utilization during" in action.get('issue', ''):
                    # Use enhanced display for low utilization recommendations
                        render_lowutilization(action)
                    else:
                        # Determine priority styling
                        priority_config = {
                            'critical': {'color': '#ff4b4b', 'emoji': '🚨', 'badge': 'CRITICAL'},
                            'high_priority': {'color': '#ff8c00', 'emoji': '⚠️', 'badge': 'HIGH PRIORITY'},
                            'opportunities': {'color': '#00cc88', 'emoji': '📈', 'badge': 'OPPORTUNITY'},
                            'operational': {'color': '#0066cc', 'emoji': '⚙️', 'badge': 'OPERATIONAL'},
                            'strategic': {'color': '#8a2be2', 'emoji': '🎯', 'badge': 'STRATEGIC'}
                        }
                        
                        category = action.get('priority_category', 'operational')
                        config = priority_config.get(category, priority_config['operational'])
                        
                        # Create priority card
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
                                        {config['emoji']} Action #{i}: {action.get('issue', 'Business Optimization')}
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
                            
                            # Action details in columns
                            action_col1, action_col2, action_col3 = st.columns([2, 2, 1])
                            
                            with action_col1:
                                st.write("**🎯 What You Need to Do:**")
                                st.write(action.get('action', 'Action details not available'))
                            
                            with action_col2:
                                st.write("**💡 Business Impact:**")
                                st.write(action.get('impact', 'Impact assessment pending'))
                            
                            with action_col3:
                                st.write("**⏰ Timeline:**")
                                timeline = action.get('timeline', 'TBD')
                                
                                # Style timeline based on urgency
                                if any(word in timeline.lower() for word in ['immediate', 'week', 'urgent']):
                                    st.error(f"🔥 {timeline}")
                                elif 'month' in timeline.lower():
                                    st.warning(f"📅 {timeline}")
                                else:
                                    st.info(f"📆 {timeline}")
                            
                            st.divider()
                else:
                    st.success("🎉 Excellent! No immediate actions required. Your business is running smoothly!")
                
            # === DETAILED ANALYSIS TABS ===
            st.subheader("📋 Detailed Business Analysis")
            
            recommendations_by_category = recs.get('recommendations_by_category', {})
            
            # Filter categories with actual recommendations
            active_categories = [(cat, items) for cat, items in recommendations_by_category.items() if items]
            
            if active_categories:
                # Create category tabs
                tab_names = []
                tab_configs = {
                    'critical': '🚨 Critical Issues',
                    'high_priority': '⚠️ High Priority', 
                    'opportunities': '📈 Growth Opportunities',
                    'operational': '⚙️ Operations',
                    'strategic': '🎯 Strategic Planning'
                }
                
                for category, items in active_categories:
                    tab_names.append(f"{tab_configs.get(category, category.title())} ({len(items)})")
                
                tabs = st.tabs(tab_names)
                
                for tab, (category, items) in zip(tabs, active_categories):
                    with tab:
                        category_emoji = {
                            'critical': '🚨',
                            'high_priority': '⚠️',
                            'opportunities': '📈',
                            'operational': '⚙️',
                            'strategic': '🎯'
                        }.get(category, '📋')
                        
                        st.write(f"### {category_emoji} {category.replace('_', ' ').title()} Analysis")
                        
                        # Category description
                        category_descriptions = {
                            'critical': "Issues that require immediate attention to prevent revenue loss or customer dissatisfaction.",
                            'high_priority': "Important improvements that should be addressed within the next few weeks.",
                            'opportunities': "Growth strategies to increase revenue and expand your business.",
                            'operational': "Day-to-day optimizations to improve efficiency and customer experience.",
                            'strategic': "Long-term planning recommendations for sustainable business growth."
                        }
                        
                        if category in category_descriptions:
                            st.info(f"💡 {category_descriptions[category]}")
                        
                        # Display recommendations in this category
                        for i, item in enumerate(items, 1):
                            with st.expander(f"Recommendation {i}: {item.get('issue', 'Business Issue')}", expanded=(category=='critical')):
                                
                                rec_col1, rec_col2 = st.columns([3, 1])
                                
                                with rec_col1:
                                    st.write("**📋 Issue Identified:**")
                                    st.write(f"*{item.get('issue', 'Issue not specified')}*")
                                    
                                    st.write("**🎯 Recommended Solution:**")
                                    st.write(item.get('action', 'Action not specified'))
                                    
                                    st.write("**💎 Expected Business Impact:**")
                                    st.write(item.get('impact', 'Impact assessment pending'))
                                
                                with rec_col2:
                                    st.write("**⏱️ Implementation Time:**")
                                    timeline = item.get('timeline', 'TBD')
                                    
                                    if 'week' in timeline.lower() or 'immediate' in timeline.lower():
                                        st.error(f"🔥 {timeline}")
                                        st.write("**🚨 Urgency: HIGH**")
                                    elif 'month' in timeline.lower():
                                        st.warning(f"📅 {timeline}")
                                        st.write("**📅 Plan ahead**")
                                    else:
                                        st.info(f"📆 {timeline}")
                                        st.write("**🎯 Strategic**")
                                    
                                    # Implementation complexity
                                    if category == 'critical':
                                        st.error("🔴 **Critical Priority**")
                                    elif category == 'opportunities':
                                        st.success("💚 **Growth Opportunity**")
                                    elif category == 'strategic':
                                        st.info("🔵 **Strategic Initiative**")
            else:
                st.success("🌟 Outstanding! Your business is performing optimally across all areas. Keep up the excellent work!")
            
            # === IMPLEMENTATION ROADMAP ===
            st.subheader("🗺️ Your Implementation Roadmap")
            st.write("*Follow this timeline to systematically improve your business*")
            
            roadmap = recs.get('implementation_roadmap', {})
            
            if any(roadmap.values()):
                # Create timeline tabs
                timeline_tabs = st.tabs([
                    f"📅 This Week ({len(roadmap.get('week_1', []))})",
                    f"📆 Next 2-4 Weeks ({len(roadmap.get('weeks_2_4', []))})",
                    f"🗓️ Months 2-3 ({len(roadmap.get('month_2_3', []))})",
                    f"📊 Long-term ({len(roadmap.get('quarter_2_plus', []))})"
                ])
                
                roadmap_configs = [
                    ("week_1", "This Week - Immediate Actions", "🔥", "Start these actions immediately for quick impact"),
                    ("weeks_2_4", "Weeks 2-4 - Short-term Improvements", "⚡", "Plan and execute these within the next month"),
                    ("month_2_3", "Months 2-3 - Medium-term Strategy", "📈", "Strategic improvements for sustained growth"),
                    ("quarter_2_plus", "Long-term - Future Planning", "🎯", "Long-term initiatives for competitive advantage")
                ]
                
                for tab, (period, title, emoji, description) in zip(timeline_tabs, roadmap_configs):
                    with tab:
                        st.write(f"### {emoji} {title}")
                        st.info(description)
                        
                        period_items = roadmap.get(period, [])
                        
                        if period_items:
                            for i, item in enumerate(period_items, 1):
                                with st.container():
                                    # Timeline item card
                                    st.markdown(f"""
                                    <div style="
                                        background: #f8f9fa; 
                                        padding: 1rem; 
                                        margin: 0.5rem 0; 
                                        border-radius: 0.5rem;
                                        border-left: 4px solid {'#ff4444' if period == 'week_1' else '#ffaa00' if period == 'weeks_2_4' else '#0088cc'};
                                    ">
                                        <h4 style="margin: 0 0 0.5rem 0;">Action {i}: {item.get('issue', 'Business Action')}</h4>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    road_col1, road_col2 = st.columns([2, 1])
                                    
                                    with road_col1:
                                        st.write("**🎯 Action Plan:**")
                                        st.write(item.get('action', 'Action details'))
                                        
                                        st.write("**🎁 Benefits:**")
                                        st.write(item.get('impact', 'Impact details'))
                                    
                                    with road_col2:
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
                                        
                                        if period == "week_1":
                                            st.error("⚡ **START NOW!**")
                                        elif period == "weeks_2_4":
                                            st.warning("📅 **Plan This Month**")
                                        else:
                                            st.info("📆 **Future Planning**")
                                    
                                    st.divider()
                        else:
                            st.success(f"✅ No actions scheduled for this period. You're ahead of the curve!")
            else:
                st.info("📅 Your business is running smoothly! No specific timeline actions needed at this moment.")
            
            # === BUSINESS INTELLIGENCE SUMMARY ===
            st.subheader("🧠 AI Business Intelligence Summary")
            
            intel_col1, intel_col2 = st.columns(2)
            
            with intel_col1:
                st.write("#### 💡 Key AI Insights")
                
                total_recs = len(recs.get('prioritized_recommendations', []))
                
                if total_recs == 0:
                    st.success("🎉 **Exceptional Performance!** Your business operations are highly optimized. The AI found no areas requiring immediate improvement.")
                elif summary.get('critical_issues', 0) > 0:
                    st.error(f"🚨 **Attention Required**: {summary['critical_issues']} critical issues detected that could significantly impact your revenue if not addressed.")
                elif summary.get('high_priority_items', 0) > 0:
                    st.warning(f"⚠️ **Improvement Opportunities**: {summary['high_priority_items']} high-priority areas identified for business enhancement.")
                else:
                    st.info(f"📈 **Growth Mode**: {summary.get('growth_opportunities', 0)} strategic opportunities identified to scale your business.")
                
                # Quick wins highlight
                if summary.get('quick_wins', 0) > 0:
                    st.success(f"⚡ **Quick Wins Available**: {summary['quick_wins']} actions can be implemented within weeks for immediate results!")
            
            with intel_col2:
                st.write("#### 🎯 Business Focus Areas")
                
                all_recs = recs.get('prioritized_recommendations', [])
                
                if all_recs:
                    # Analyze recommendation themes
                    automation_count = len([r for r in all_recs if any(word in r.get('action', '').lower() for word in ['automat', 'system', 'software'])])
                    revenue_count = len([r for r in all_recs if any(word in r.get('impact', '').lower() for word in ['revenue', 'income', 'profit', 'money'])])
                    customer_count = len([r for r in all_recs if any(word in r.get('action', '').lower() for word in ['customer', 'client', 'retention', 'loyalty'])])
                    efficiency_count = len([r for r in all_recs if any(word in r.get('impact', '').lower() for word in ['efficiency', 'time', 'manual', 'process'])])
                    
                    if automation_count > 0:
                        st.info(f"🤖 **{automation_count} Automation Opportunities** - Reduce manual work and errors")
                    if revenue_count > 0:
                        st.info(f"💰 **{revenue_count} Revenue Strategies** - Direct income enhancement tactics")
                    if customer_count > 0:
                        st.info(f"👥 **{customer_count} Customer Experience** - Improve satisfaction and retention")
                    if efficiency_count > 0:
                        st.info(f"⚙️ **{efficiency_count} Efficiency Gains** - Streamline operations")
                    
                    if not any([automation_count, revenue_count, customer_count, efficiency_count]):
                        st.info("🎯 **Strategic Focus** - Long-term competitive positioning")
                else:
                    st.success("✨ **Optimized Operations** - Your business is running at peak efficiency!")
            
            # === EXPORT AND ACTION CENTERS ===
            st.subheader("📤 Export Reports & Take Action")
            
            export_col1, export_col2, export_col3, export_col4 = st.columns(4)
            
            with export_col1:
                # Executive summary for leadership
                executive_summary = {
                    "report_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "business_health": {
                        "total_insights": summary.get('total_recommendations', 0),
                        "critical_issues": summary.get('critical_issues', 0),
                        "growth_opportunities": summary.get('growth_opportunities', 0),
                        "revenue_impact": summary.get('estimated_revenue_impact', 0)
                    },
                    "top_priorities": top_actions[:3],
                    "immediate_actions": len(roadmap.get('week_1', [])),
                    "ai_recommendation": "Focus on immediate actions first, then systematic implementation of strategic initiatives."
                }
                
                st.download_button(
                    label="📊 Executive Report",
                    data=json.dumps(executive_summary, indent=2),
                    file_name=f"executive_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    help="Summary for business owners and managers"
                )
            
            with export_col2:
                # Action plan for operational teams
                action_plan = {
                    "implementation_guide": roadmap,
                    "detailed_actions": all_recs,
                    "success_metrics": "Track revenue, customer satisfaction, and operational efficiency",
                    "review_schedule": "Monthly review recommended for optimal results"
                }
                
                st.download_button(
                    label="📋 Action Plan",
                    data=json.dumps(action_plan, indent=2),
                    file_name=f"action_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    help="Detailed implementation guide for teams"
                )
            
            with export_col3:
                # Technical report for analysts
                st.download_button(
                    label="📄 Technical Report",
                    data=json.dumps(recommendations_data, indent=2),
                    file_name=f"ai_recommendations_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    help="Complete AI analysis with all technical details"
                )
            
            with export_col4:
                # Quick reference checklist
                checklist = {
                    "immediate_todos": [item.get('action', '') for item in roadmap.get('week_1', [])],
                    "this_month": [item.get('action', '') for item in roadmap.get('weeks_2_4', [])],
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
            
            # === HELP AND GUIDANCE ===
            with st.expander("❓ How to Maximize These AI Recommendations"):
                help_col1, help_col2 = st.columns(2)
                
                with help_col1:
                    st.write("""
                    ### 🚀 Implementation Strategy
                    
                    **1. Start with Critical Issues** 🚨
                    - Address red-flagged items within 24-48 hours
                    - These directly impact revenue and customer satisfaction
                    - Don't delay - immediate action prevents bigger problems
                    
                    **2. Execute Quick Wins** ⚡
                    - Implement "This Week" actions for immediate results
                    - Low effort, high impact improvements
                    - Build momentum for larger changes
                    
                    **3. Plan Strategic Initiatives** 📈
                    - Use the roadmap for systematic improvement
                    - Strategic recommendations build long-term advantage
                    - Allocate resources and assign ownership
                    """)
                
                with help_col2:
                    st.write("""
                    ### 📊 Tracking Success
                    
                    **4. Monitor Key Metrics** 📈
                    - Track metrics mentioned in each recommendation
                    - Set up monthly reviews to measure progress
                    - Adjust strategies based on results
                    
                    **5. Team Coordination** 🤝
                    - Share Executive Report with leadership
                    - Use Action Plans to delegate specific tasks
                    - Regular team meetings to track progress
                    
                    **6. Continuous Improvement** 🔄
                    - Re-run AI analysis monthly
                    - Compare improvements over time
                    - Adapt recommendations to changing business needs
                    """)
            
            
        
        else:
            st.error("❌ Unable to generate recommendations. Please check your data and try again.")
            
            # Enhanced troubleshooting
            with st.expander("🔧 Troubleshooting Guide"):
                st.write("""
                ### Common Issues & Solutions
                
                **🔍 No Data Available**
                - Ensure booking data is uploaded correctly
                - Check that file format is supported (CSV, Excel)
                - Verify data contains required columns
                
                **📊 Insufficient Data Volume**
                - Need minimum 50+ bookings for meaningful analysis
                - More data = more accurate recommendations
                - Consider analyzing longer time periods
                
                **🔌 Connection Issues**
                - Refresh the page and try again
                - Check your internet connection
                - Clear browser cache if issues persist
                
                **📋 Missing Data Fields**
                - Ensure data includes: dates, customer info, booking values
                - Add missing columns for enhanced analysis
                - Contact support for data structure guidance
                
                **🆘 Need Additional Help?**
                - Contact technical support with error details
                - Share sample data for analysis
                - Schedule consultation for advanced setup
                """)
def render_lowutilization(recommendation_data):
    """Enhanced display for the low utilization recommendation"""
    
    # Extract the hour data (assuming it's in the issue field)
    import re
    hour_pattern = r'\[([0-9, ]+)\]'
    issue_text = recommendation_data.get('issue', '')
    
    # Extract hours from the pattern [5, 3, 4, 1, 0]
    hours_match = re.search(hour_pattern, issue_text)
    if hours_match:
        hour_string = hours_match.group(1)
        low_utilization_hours = [int(x.strip()) for x in hour_string.split(',')]
        
        # Convert to business-friendly format
        readable_hours = format_business_hours(low_utilization_hours)
        time_periods = categorize_time_periods(low_utilization_hours)
        
        # Enhanced display
        st.markdown(f"""
        <div style="
            padding: 1.5rem; 
            border-left: 6px solid #00cc88; 
            background: linear-gradient(90deg, rgba(0,204,136,0.05) 0%, rgba(0,204,136,0.02) 100%);
            margin: 1rem 0; 
            border-radius: 0.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h3 style="margin: 0; color: #00cc88;">
                    📈 Action #1: Optimize Off-Peak Hours for Better Revenue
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
        
        # Business-friendly explanation
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.write("**🎯 Business Opportunity:**")
            st.write("Your facility has low booking activity during specific time periods, representing untapped revenue potential.")
            
            st.write("**📊 Affected Time Periods:**")
            for period_info in time_periods:
                period_hours = [f"{h}:00" for h in period_info['hours']]
                st.write(f"• **{period_info['period']}**: {', '.join(period_hours)} ({period_info['count']} hour{'s' if period_info['count'] > 1 else ''})")
        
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
            
            st.write("**💰 Impact:**")
            st.success("30-40% capacity boost")
            
            st.write("**🎯 Focus:**")
            st.info("💚 Growth Opportunity")
        
        # Additional business insights
        st.write("### 🧠 Business Intelligence Insights")
        
        insight_col1, insight_col2 = st.columns(2)
        
        with insight_col1:
            st.info(f"""
            **📈 Revenue Opportunity Analysis:**
            
            • **Underutilized Hours**: {len(low_utilization_hours)} time slots
            • **Primary Period**: {time_periods[0]['period'] if time_periods else 'Various'}
            • **Opportunity Type**: Off-peak monetization
            • **Competition Factor**: Likely low competition during these hours
            • **Customer Segment**: Night shift workers, early risers, insomniacs
            """)
        
        with insight_col2:
            st.success(f"""
            **💡 Implementation Strategy:**
            
            • **Week 1**: Design promotion materials and pricing
            • **Week 2**: Launch 'Happy Hours' campaign  
            • **Month 1**: Monitor uptake and adjust pricing
            • **Success Metric**: 30% increase in off-peak bookings
            • **Revenue Impact**: Fill {len(low_utilization_hours)} additional slots daily
            """)
        
        # Actionable next steps
        st.write("### ✅ Your Action Checklist")
        
        checklist_items = [
            "📱 Update your booking system with new 'Happy Hours' pricing",
            "📢 Create marketing materials highlighting the discount periods", 
            f"🕐 Set special rates for {', '.join([f'{h}:00-{h+1}:00' for h in sorted(low_utilization_hours)])}",
            "👥 Target marketing to shift workers and early risers",
            "📊 Track booking increases in these specific time slots",
            "💬 Gather customer feedback on the new pricing structure"
        ]
        
        for i, item in enumerate(checklist_items, 1):
            st.write(f"{i}. {item}")
        
        # ROI Calculator
        with st.expander("💰 Revenue Impact Calculator"):
            st.write("**Estimate your potential additional revenue:**")
            
            calc_col1, calc_col2 = st.columns(2)
            
            with calc_col1:
                avg_booking_value = st.number_input("Average booking value (₹)", value=100, min_value=50)
                current_daily_bookings = st.number_input("Current daily bookings", value=10, min_value=1)
            
            with calc_col2:
                expected_increase = st.slider("Expected booking increase (%)", 10, 50, 30)
                discount_offered = st.slider("Discount offered (%)", 10, 30, 20)
            
            # Calculate potential impact
            additional_bookings = (current_daily_bookings * expected_increase / 100)
            discounted_price = avg_booking_value * (1 - discount_offered / 100)
            daily_additional_revenue = additional_bookings * discounted_price
            monthly_additional_revenue = daily_additional_revenue * 30
            
            st.success(f"""
            **💰 Projected Results:**
            • Additional daily bookings: {additional_bookings:.1f}
            • Revenue per discounted booking: ₹{discounted_price:.0f}
            • Additional daily revenue: ₹{daily_additional_revenue:.0f}
            • **Additional monthly revenue: ₹{monthly_additional_revenue:.0f}**
            """)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.models.readiness_model import ReadinessCalculator
from src.utils import generate_sample_personnel_data, generate_shift_schedule

# Page config
st.set_page_config(
    page_title="Resource Readiness Planning",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #38bdf8;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #38bdf8;
    }
    .stAlert {
        background-color: #1e293b;
        border-left-color: #38bdf8;
    }
    .excellent { color: #22c55e; font-weight: bold; }
    .good { color: #10b981; }
    .fair { color: #fbbf24; }
    .poor { color: #f59e0b; font-weight: bold; }
    .critical { color: #ef4444; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">👥 Resource Readiness & Workload Planning</p>', unsafe_allow_html=True)
st.markdown("**Real-time personnel readiness tracking and workforce optimization**")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")

    data_source = st.radio(
        "Data Source:",
        ["Generate Sample Data", "Upload Personnel Data"]
    )

    if data_source == "Generate Sample Data":
        n_personnel = st.slider("Number of Personnel", 20, 200, 50, 10)
        n_days = st.slider("Historical Days", 7, 90, 30, 7)
    else:
        uploaded_file = st.file_uploader("Upload CSV", type=['csv'])
        n_personnel = None
        n_days = None

    st.divider()

    st.header("📊 Analysis Settings")

    readiness_threshold = st.slider(
        "Readiness Threshold",
        0.5, 0.9, 0.75, 0.05,
        help="Minimum acceptable readiness score"
    )

    show_predictions = st.checkbox(
        "Show Trend Predictions",
        value=True,
        help="Display readiness trend forecasts"
    )

    st.divider()

    run_analysis = st.button("🚀 Run Readiness Analysis", type="primary", use_container_width=True)

# Main content
if run_analysis:
    with st.spinner("🔄 Loading and analyzing personnel data..."):

        # Load or generate data
        if data_source == "Generate Sample Data":
            st.info(f"📊 Generating data for {n_personnel} personnel over {n_days} days...")
            personnel_df = generate_sample_personnel_data(n_personnel=n_personnel, days=n_days, output_path=None)
        else:
            if uploaded_file is not None:
                personnel_df = pd.read_csv(uploaded_file)
                st.success(f"✅ Loaded {len(personnel_df):,} records from uploaded file")
            else:
                st.error("❌ Please upload a CSV file")
                st.stop()

        # Initialize calculator
        calculator = ReadinessCalculator()

        # Calculate readiness
        with st.spinner("🔧 Calculating readiness scores..."):
            readiness_results = calculator.calculate_readiness(personnel_df)

    # Get latest readiness status
    latest_date = personnel_df['date'].max()
    latest_data = readiness_results[readiness_results['date'] == latest_date]

    # Results Section
    st.success("✅ Analysis Complete!")

    # Key Metrics Row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Personnel",
            f"{len(latest_data):,}",
            help="Total number of personnel tracked"
        )

    with col2:
        avg_readiness = latest_data['readiness_score'].mean()
        st.metric(
            "Average Readiness",
            f"{avg_readiness:.1%}",
            help="Overall workforce readiness score"
        )

    with col3:
        ready_count = (latest_data['readiness_score'] >= readiness_threshold).sum()
        ready_pct = ready_count / len(latest_data)
        st.metric(
            f"Ready (>{readiness_threshold:.0%})",
            f"{ready_count}",
            f"{ready_pct:.1%}",
            help="Personnel meeting readiness threshold"
        )

    with col4:
        at_risk = (latest_data['readiness_score'] < 0.60).sum()
        at_risk_pct = at_risk / len(latest_data)
        st.metric(
            "At Risk (<60%)",
            f"{at_risk}",
            f"{at_risk_pct:.1%}",
            delta_color="inverse",
            help="Personnel requiring immediate attention"
        )

    # Readiness Category Breakdown
    st.divider()
    st.subheader("📊 Readiness Category Distribution")

    col1, col2 = st.columns([2, 1])

    with col1:
        # Category counts
        category_counts = latest_data['readiness_category'].value_counts()
        category_order = ['Critical', 'Poor', 'Fair', 'Good', 'Excellent']
        category_counts = category_counts.reindex(category_order, fill_value=0)

        fig1 = px.bar(
            x=category_counts.index,
            y=category_counts.values,
            title="Personnel by Readiness Category",
            labels={'x': 'Category', 'y': 'Personnel Count'},
            color=category_counts.index,
            color_discrete_map={
                'Excellent': '#22c55e',
                'Good': '#10b981',
                'Fair': '#fbbf24',
                'Poor': '#f59e0b',
                'Critical': '#ef4444'
            }
        )
        fig1.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # Pie chart
        fig2 = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="Category Distribution",
            color=category_counts.index,
            color_discrete_map={
                'Excellent': '#22c55e',
                'Good': '#10b981',
                'Fair': '#fbbf24',
                'Poor': '#f59e0b',
                'Critical': '#ef4444'
            }
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # Component Analysis
    st.divider()
    st.subheader("🔍 Readiness Component Analysis")

    col1, col2 = st.columns(2)

    with col1:
        # Component scores
        components = ['availability', 'training', 'equipment', 'rest', 'experience']
        component_scores = [latest_data[comp].mean() for comp in components]
        component_names = ['Availability', 'Training', 'Equipment', 'Rest', 'Experience']

        fig3 = go.Figure(data=go.Bar(
            x=component_names,
            y=component_scores,
            marker_color=['#38bdf8', '#3b82f6', '#6366f1', '#8b5cf6', '#a855f7'],
            text=[f"{score:.1%}" for score in component_scores],
            textposition='outside'
        ))
        fig3.update_layout(
            title="Average Component Scores",
            yaxis_title="Score",
            yaxis=dict(range=[0, 1.1], tickformat='.0%'),
            height=400
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        # Radar chart
        fig4 = go.Figure(data=go.Scatterpolar(
            r=component_scores + [component_scores[0]],  # Close the polygon
            theta=component_names + [component_names[0]],
            fill='toself',
            line_color='#38bdf8',
            fillcolor='rgba(56, 189, 248, 0.3)'
        ))
        fig4.update_layout(
            title="Readiness Component Profile",
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], tickformat='.0%')
            ),
            height=400
        )
        st.plotly_chart(fig4, use_container_width=True)

    # Trend Analysis
    st.divider()
    st.subheader("📈 Readiness Trend Analysis")

    # Daily readiness trend
    daily_avg = readiness_results.groupby('date')['readiness_score'].agg(['mean', 'std']).reset_index()
    daily_avg['date'] = pd.to_datetime(daily_avg['date'])

    fig5 = go.Figure()

    # Add average line
    fig5.add_trace(go.Scatter(
        x=daily_avg['date'],
        y=daily_avg['mean'],
        mode='lines+markers',
        name='Average Readiness',
        line=dict(color='#38bdf8', width=3),
        marker=dict(size=6)
    ))

    # Add confidence band
    fig5.add_trace(go.Scatter(
        x=daily_avg['date'].tolist() + daily_avg['date'].tolist()[::-1],
        y=(daily_avg['mean'] + daily_avg['std']).tolist() + (daily_avg['mean'] - daily_avg['std']).tolist()[::-1],
        fill='toself',
        fillcolor='rgba(56, 189, 248, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        name='Std Dev',
        showlegend=True
    ))

    # Add threshold line
    fig5.add_hline(
        y=readiness_threshold,
        line_dash="dash",
        line_color="orange",
        annotation_text=f"Target: {readiness_threshold:.0%}"
    )

    fig5.update_layout(
        title="Readiness Score Over Time",
        xaxis_title="Date",
        yaxis_title="Readiness Score",
        yaxis=dict(tickformat='.0%'),
        height=400,
        hovermode='x unified'
    )
    st.plotly_chart(fig5, use_container_width=True)

    # Trend statistics
    trend_start = daily_avg['mean'].iloc[0]
    trend_end = daily_avg['mean'].iloc[-1]
    trend_change = trend_end - trend_start

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Starting Readiness", f"{trend_start:.1%}")
    with col2:
        st.metric("Current Readiness", f"{trend_end:.1%}", f"{trend_change:+.1%}")
    with col3:
        trend_direction = "📈 Improving" if trend_change > 0 else "📉 Declining" if trend_change < 0 else "➡️ Stable"
        st.info(f"**Trend:** {trend_direction}")

    # Workload Analysis
    st.divider()
    st.subheader("⏰ Workload & Utilization Analysis")

    col1, col2 = st.columns(2)

    with col1:
        # Hours worked distribution
        fig6 = px.histogram(
            personnel_df,
            x='hours_worked',
            nbins=20,
            title="Daily Hours Worked Distribution",
            labels={'hours_worked': 'Hours Worked', 'count': 'Frequency'},
            color_discrete_sequence=['#3b82f6']
        )
        fig6.add_vline(x=8, line_dash="dash", line_color="orange", annotation_text="Standard: 8h")
        st.plotly_chart(fig6, use_container_width=True)

    with col2:
        # Overtime by role
        if 'role' in personnel_df.columns:
            overtime_by_role = personnel_df.groupby('role')['overtime_hours'].sum().sort_values(ascending=False)
            fig7 = px.bar(
                x=overtime_by_role.values,
                y=overtime_by_role.index,
                orientation='h',
                title="Total Overtime by Role",
                labels={'x': 'Total Overtime Hours', 'y': 'Role'},
                color_discrete_sequence=['#f59e0b']
            )
            st.plotly_chart(fig7, use_container_width=True)

    # Workload metrics
    total_hours = personnel_df['hours_worked'].sum()
    total_overtime = personnel_df['overtime_hours'].sum()
    avg_hours_per_day = personnel_df.groupby('personnel_id')['hours_worked'].mean().mean()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Hours Worked", f"{total_hours:,.0f}")
    with col2:
        st.metric("Total Overtime", f"{total_overtime:,.0f}", f"{total_overtime/total_hours:.1%}")
    with col3:
        st.metric("Avg Hours/Person/Day", f"{avg_hours_per_day:.1f}")
    with col4:
        cost_estimate = total_overtime * 50  # $50/hour
        st.metric("Overtime Cost Est.", f"${cost_estimate:,.0f}")

    # Top and Bottom Performers
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Top 10 Most Ready Personnel")
        top_10 = latest_data.nlargest(10, 'readiness_score')[
            ['personnel_id', 'role', 'readiness_score', 'readiness_category']
        ].copy()
        top_10['readiness_score'] = top_10['readiness_score'].apply(lambda x: f"{x:.1%}")
        st.dataframe(top_10.reset_index(drop=True), use_container_width=True, hide_index=False)

    with col2:
        st.subheader("⚠️ Bottom 10 Personnel (Need Attention)")
        bottom_10 = latest_data.nsmallest(10, 'readiness_score')[
            ['personnel_id', 'role', 'readiness_score', 'readiness_category']
        ].copy()
        bottom_10['readiness_score'] = bottom_10['readiness_score'].apply(lambda x: f"{x:.1%}")
        st.dataframe(bottom_10.reset_index(drop=True), use_container_width=True, hide_index=False)

    # Recommendations
    st.divider()
    st.subheader("💡 Recommendations & Action Items")

    if at_risk > 0:
        st.error(f"⚠️ **{at_risk} personnel below 60% readiness** - Immediate action required!")
        st.markdown("""
        **Immediate Actions:**
        - Schedule rest periods for fatigued personnel
        - Provide equipment support for under-resourced staff
        - Arrange urgent training for skill gaps
        - Review and adjust workload distribution
        """)

    if total_overtime / total_hours > 0.15:
        st.warning(f"⏰ **High overtime rate ({total_overtime/total_hours:.1%})** - Consider staffing adjustments")
        overtime_reduction = total_overtime * 0.5
        savings = overtime_reduction * 50
        st.markdown(f"""
        **Optimization Scenario:**
        - Reduce overtime by 50%: **{overtime_reduction:,.0f} hours**
        - Estimated cost savings: **${savings:,.0f}**
        - Hire {int(overtime_reduction / (8 * 20))} additional personnel (based on 8h/day, 20 days/month)
        """)

    if avg_readiness >= 0.80:
        st.success("✅ **Excellent overall readiness** - Workforce performing well!")
        st.markdown("""
        **Maintain Excellence:**
        - Continue current training programs
        - Monitor for early signs of fatigue
        - Recognize high performers
        - Document best practices
        """)

    # Download Results
    st.divider()
    st.subheader("💾 Download Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        # Full analysis
        csv_all = readiness_results.to_csv(index=False)
        st.download_button(
            label="📥 Download Full Analysis (CSV)",
            data=csv_all,
            file_name=f"readiness_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        # Current status only
        csv_current = latest_data.to_csv(index=False)
        st.download_button(
            label="📊 Download Current Status (CSV)",
            data=csv_current,
            file_name=f"current_readiness_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col3:
        # At-risk personnel
        at_risk_data = latest_data[latest_data['readiness_score'] < 0.60]
        csv_at_risk = at_risk_data.to_csv(index=False)
        st.download_button(
            label="⚠️ Download At-Risk Personnel (CSV)",
            data=csv_at_risk,
            file_name=f"at_risk_personnel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

else:
    # Welcome screen
    st.info("👈 Configure settings in the sidebar and click **Run Readiness Analysis** to start!")

    st.markdown("""
    ### 🎯 Features:
    - **Multi-Component Readiness Model**: Availability, Training, Equipment, Rest, Experience
    - **Real-time Tracking**: Monitor workforce readiness across entire organization
    - **Trend Analysis**: Historical patterns and predictive insights
    - **Workload Optimization**: Identify overtime issues and staffing needs
    - **Risk Identification**: Automatic flagging of at-risk personnel
    - **Interactive Visualizations**: Explore readiness patterns and distributions
    - **Actionable Recommendations**: Data-driven workforce management suggestions
    - **Export Results**: Download analysis results as CSV

    ### 📊 Readiness Components:
    - **Availability (30%)**: Duty status, medical holds, leave
    - **Training (25%)**: Certification status, proficiency, currency
    - **Equipment (20%)**: Equipment availability and condition
    - **Rest (15%)**: Hours since rest, consecutive duty days
    - **Experience (10%)**: Years of service, historical performance

    ### 🚀 Get Started:
    1. Choose data source (sample or upload personnel data)
    2. Set number of personnel and historical period
    3. Configure readiness threshold
    4. Click "Run Readiness Analysis"
    5. Explore results and download reports
    """)

    # Use cases
    with st.expander("💼 Common Use Cases"):
        st.markdown("""
        **Military & Security Operations**
        - Track unit readiness for deployment
        - Optimize shift schedules and rotations
        - Identify training gaps

        **Healthcare & Emergency Services**
        - Monitor staff fatigue and burnout
        - Ensure adequate coverage during shifts
        - Plan for surge capacity

        **Industrial Operations**
        - Manage certified personnel requirements
        - Track equipment allocation
        - Optimize maintenance schedules

        **Project Management**
        - Allocate resources based on readiness
        - Identify skill gaps in teams
        - Plan workforce development
        """)

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #64748b; padding: 1rem;'>
    Built with ❤️ by Kamil Nazaruk |
    <a href='https://github.com/KamilNaz/resource-readiness-planning' target='_blank'>GitHub</a> |
    <a href='https://kamilnaz.github.io' target='_blank'>Portfolio</a>
</div>
""", unsafe_allow_html=True)

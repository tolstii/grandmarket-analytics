"""
GrandMarket Analytics Platform - Executive Forecasts Page
Strategic forecasting for CEO and CFO decision-making.

Features:
- Scenario-Based P&L Forecasting (4 scenarios)
- Working Capital & Cash Conversion Cycle Analysis
- Same-Store Sales Growth Prediction
- Revenue at Risk Analysis
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict

from config.settings import Theme
from analytics.executive import (
    scenario_pnl_forecast, working_capital_analysis,
    same_store_sales_growth, revenue_at_risk_analysis,
    SCENARIOS
)
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout, format_currency, format_number_short
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the executive forecasts page"""
    create_page_header(
        "Executive Forecasts & Strategic Analytics",
        "Scenario planning, working capital optimization, and risk analysis",
        "🎯"
    )
    
    # Executive role selector
    role = st.radio(
        "Select View",
        ["📊 CFO Dashboard", "🏢 CEO Dashboard"],
        horizontal=True
    )
    
    if role == "📊 CFO Dashboard":
        _render_cfo_dashboard(data)
    else:
        _render_ceo_dashboard(data)


def _render_cfo_dashboard(data: Dict[str, pd.DataFrame]):
    """Render CFO-focused analytics"""
    st.markdown("## 📊 CFO Strategic Dashboard")
    st.markdown("*Financial forecasting, working capital optimization, and risk quantification*")
    
    tab1, tab2, tab3 = st.tabs([
        "📈 Scenario P&L Forecast",
        "💵 Working Capital & CCC",
        "⚠️ Revenue at Risk"
    ])
    
    with tab1:
        _render_scenario_forecast(data)
    
    with tab2:
        _render_working_capital(data)
    
    with tab3:
        _render_revenue_risk(data)


def _render_ceo_dashboard(data: Dict[str, pd.DataFrame]):
    """Render CEO-focused analytics"""
    st.markdown("## 🏢 CEO Strategic Dashboard")
    st.markdown("*Growth metrics, performance comparison, and strategic risk overview*")
    
    tab1, tab2, tab3 = st.tabs([
        "📊 Same-Store Sales Growth",
        "🎯 Strategic Scenarios",
        "🔍 Risk Overview"
    ])
    
    with tab1:
        _render_sss_analysis(data)
    
    with tab2:
        _render_strategic_scenarios(data)
    
    with tab3:
        _render_risk_overview(data)


def _render_scenario_forecast(data: Dict[str, pd.DataFrame]):
    """Render scenario-based P&L forecast"""
    st.subheader("📈 Scenario-Based P&L Forecast")
    
    # Controls
    col1, col2 = st.columns([1, 3])
    with col1:
        horizon = st.selectbox("Forecast Horizon", [6, 12, 18, 24], index=1)
    
    with st.spinner("Generating scenario forecasts..."):
        forecast = scenario_pnl_forecast(data, horizon_months=horizon)
    
    # Summary metrics for each scenario
    st.markdown("### Scenario Summary")
    
    cols = st.columns(4)
    for idx, (key, scenario) in enumerate(forecast['scenarios'].items()):
        with cols[idx]:
            color = {
                'base': Theme.ACCENT_BLUE,
                'upside': Theme.ACCENT_GREEN,
                'downside': Theme.ACCENT_ORANGE,
                'stress': Theme.ACCENT_RED
            }.get(key, Theme.TEXT_PRIMARY)
            
            st.markdown(f"""
            <div style="background: {Theme.SURFACE}; padding: 15px; border-radius: 8px; 
                        border-left: 4px solid {color};">
                <h4 style="margin: 0; color: {color};">{scenario['name']}</h4>
                <p style="color: {Theme.TEXT_SECONDARY}; font-size: 0.8rem; margin: 5px 0;">
                    {SCENARIOS[key].description[:50]}...
                </p>
                <p style="font-size: 1.5rem; margin: 10px 0; color: {Theme.TEXT_PRIMARY};">
                    {format_number_short(scenario['annual_revenue'])}
                </p>
                <p style="color: {Theme.TEXT_SECONDARY}; font-size: 0.85rem;">
                    EBITDA: {format_number_short(scenario['annual_ebitda'])}<br>
                    Margin: {scenario['avg_ebitda_margin']:.1f}%
                </p>
                <p style="color: {Theme.TEXT_MUTED}; font-size: 0.75rem;">
                    Probability: {SCENARIOS[key].probability*100:.0f}%
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    # Scenario comparison chart
    st.markdown("### Revenue Trajectory by Scenario")
    
    monthly_df = forecast['monthly_df']
    fig = go.Figure()
    
    colors = {
        'Base Case': Theme.ACCENT_BLUE,
        'Upside': Theme.ACCENT_GREEN,
        'Downside': Theme.ACCENT_ORANGE,
        'Stress Test': Theme.ACCENT_RED
    }
    
    for scenario_name in monthly_df['scenario'].unique():
        scenario_data = monthly_df[monthly_df['scenario'] == scenario_name]
        fig.add_trace(go.Scatter(
            x=scenario_data['month'],
            y=scenario_data['revenue'],
            mode='lines+markers',
            name=scenario_name,
            line=dict(color=colors.get(scenario_name, Theme.ACCENT_BLUE), width=2)
        ))
    
    fig.update_layout(**get_plotly_layout())
    fig.update_layout(
        yaxis_title="Monthly Revenue ($)",
        xaxis_title="Month",
        legend=dict(orientation="h", yanchor="bottom", y=1.02)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # EBITDA comparison
    st.markdown("### EBITDA Trajectory by Scenario")
    
    fig2 = go.Figure()
    for scenario_name in monthly_df['scenario'].unique():
        scenario_data = monthly_df[monthly_df['scenario'] == scenario_name]
        fig2.add_trace(go.Scatter(
            x=scenario_data['month'],
            y=scenario_data['ebitda'],
            mode='lines+markers',
            name=scenario_name,
            line=dict(color=colors.get(scenario_name, Theme.ACCENT_BLUE), width=2)
        ))
    
    fig2.update_layout(**get_plotly_layout())
    fig2.update_layout(
        yaxis_title="Monthly EBITDA ($)",
        xaxis_title="Month"
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    # Expected value and risk metrics
    st.markdown("### Risk-Adjusted Projections")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Expected Revenue (Probability-Weighted)",
            format_number_short(forecast['summary']['expected_revenue'])
        )
    with col2:
        st.metric(
            "Downside Risk vs Base",
            f"-{format_number_short(forecast['summary']['downside_risk'])}"
        )
    with col3:
        st.metric(
            "Upside Potential vs Base",
            f"+{format_number_short(forecast['summary']['upside_potential'])}"
        )
    
    create_explanation_box(
        "Understanding Scenario Forecasts",
        f"""<b>Base Case ({SCENARIOS['base'].probability*100:.0f}% probability):</b> 
        Current trajectory with normal seasonality.<br><br>
        <b>Upside ({SCENARIOS['upside'].probability*100:.0f}% probability):</b> 
        {SCENARIOS['upside'].revenue_multiplier*100-100:.0f}% revenue uplift from strong demand.<br><br>
        <b>Downside ({SCENARIOS['downside'].probability*100:.0f}% probability):</b> 
        {100-SCENARIOS['downside'].revenue_multiplier*100:.0f}% revenue decline from soft demand.<br><br>
        <b>Stress Test ({SCENARIOS['stress'].probability*100:.0f}% probability):</b> 
        {100-SCENARIOS['stress'].revenue_multiplier*100:.0f}% revenue decline with cost inflation.<br><br>
        <b>Expected Value</b> is calculated as the probability-weighted average of all scenarios.""",
        "📊"
    )


def _render_working_capital(data: Dict[str, pd.DataFrame]):
    """Render working capital analysis"""
    st.subheader("💵 Working Capital & Cash Conversion Cycle")
    
    with st.spinner("Analyzing working capital..."):
        wc = working_capital_analysis(data)
    
    # Cash Conversion Cycle gauge
    ccc = wc['current_metrics']['ccc']
    target_ccc = wc['benchmarks']['ccc_target']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            "Days Sales Outstanding (DSO)",
            f"{wc['current_metrics']['dso']:.1f}",
            delta=f"Target: {wc['benchmarks']['dso_target']}"
        )
    with col2:
        st.metric(
            "Days Inventory Outstanding (DIO)",
            f"{wc['current_metrics']['dio']:.1f}",
            delta=f"Target: {wc['benchmarks']['dio_target']}"
        )
    with col3:
        st.metric(
            "Days Payables Outstanding (DPO)",
            f"{wc['current_metrics']['dpo']:.1f}",
            delta=f"Target: {wc['benchmarks']['dpo_target']}"
        )
    with col4:
        delta_color = "inverse" if ccc > target_ccc else "normal"
        st.metric(
            "Cash Conversion Cycle",
            f"{ccc:.1f} days",
            delta=f"{'Above' if ccc > target_ccc else 'Below'} target ({target_ccc}d)"
        )
    
    # CCC visualization
    st.markdown("### Cash Conversion Cycle Breakdown")
    
    fig = go.Figure(go.Waterfall(
        name="CCC",
        orientation="v",
        x=["DSO", "DIO", "DPO", "CCC"],
        y=[
            wc['current_metrics']['dso'],
            wc['current_metrics']['dio'],
            -wc['current_metrics']['dpo'],
            0  # Total will be auto-calculated
        ],
        measure=["relative", "relative", "relative", "total"],
        connector={"line": {"color": Theme.TEXT_MUTED}},
        increasing={"marker": {"color": Theme.ACCENT_ORANGE}},
        decreasing={"marker": {"color": Theme.ACCENT_GREEN}},
        totals={"marker": {"color": Theme.ACCENT_BLUE}}
    ))
    
    fig.update_layout(**get_plotly_layout())
    fig.update_layout(yaxis_title="Days")
    st.plotly_chart(fig, use_container_width=True)
    
    # Working Capital Components
    st.markdown("### Working Capital Position")
    
    col1, col2 = st.columns(2)
    with col1:
        wc_data = pd.DataFrame({
            'Component': ['Accounts Receivable', 'Inventory', 'Accounts Payable'],
            'Value': [
                wc['working_capital']['accounts_receivable'],
                wc['working_capital']['inventory_value'],
                -wc['working_capital']['accounts_payable']
            ]
        })
        
        fig2 = px.bar(
            wc_data, x='Component', y='Value',
            color='Value',
            color_continuous_scale=['#059669', '#059669', '#ef4444']
        )
        fig2.update_layout(**get_plotly_layout())
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        st.markdown("### Working Capital Metrics")
        st.write(f"**Current Assets:** {format_currency(wc['working_capital']['current_assets'])}")
        st.write(f"**Current Liabilities:** {format_currency(wc['working_capital']['current_liabilities'])}")
        st.write(f"**Net Working Capital:** {format_currency(wc['working_capital']['net_working_capital'])}")
        st.write(f"**Current Ratio:** {wc['working_capital']['wc_ratio']:.2f}x")
    
    # Improvement opportunities
    st.markdown("### 💰 Cash Liberation Opportunity")
    
    opp = wc['improvement_opportunity']
    total_opp = opp['total_opportunity']
    
    st.success(f"**${total_opp:,.0f}** in cash could be freed by optimizing working capital to benchmark levels")
    
    opp_data = pd.DataFrame({
        'Initiative': ['Reduce DSO', 'Optimize Inventory', 'Extend Payables'],
        'Cash Freed': [opp['dso_improvement'], opp['dio_improvement'], opp['dpo_improvement']]
    })
    
    fig3 = px.bar(opp_data, x='Initiative', y='Cash Freed', color='Cash Freed',
                  color_continuous_scale=['#1E40AF', '#059669'])
    fig3.update_layout(**get_plotly_layout())
    st.plotly_chart(fig3, use_container_width=True)
    
    create_recommendation([
        {"title": "Accelerate AR Collection",
         "desc": f"Offer 2% discount for payment within 10 days to reduce DSO from {wc['current_metrics']['dso']:.0f} to {wc['benchmarks']['dso_target']} days.",
         "impact": f"Free ${opp['dso_improvement']:,.0f} in cash"},
        {"title": "Implement Lean Inventory",
         "desc": f"Apply ABC analysis to reduce DIO from {wc['current_metrics']['dio']:.0f} to {wc['benchmarks']['dio_target']} days.",
         "impact": f"Free ${opp['dio_improvement']:,.0f} in cash"},
        {"title": "Negotiate Supplier Terms",
         "desc": f"Extend payment terms with top 10 suppliers to {wc['benchmarks']['dpo_target']} days.",
         "impact": f"Free ${opp['dpo_improvement']:,.0f} in cash"}
    ], priority="high")


def _render_revenue_risk(data: Dict[str, pd.DataFrame]):
    """Render revenue at risk analysis"""
    st.subheader("⚠️ Revenue at Risk Analysis")
    
    with st.spinner("Analyzing revenue risks..."):
        risk = revenue_at_risk_analysis(data)
    
    # Summary
    summary = risk['summary']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("90-Day Revenue Base", format_number_short(summary['total_revenue_90d']))
    with col2:
        st.metric(
            "Total Revenue at Risk",
            format_number_short(summary['total_at_risk']),
            delta=f"{summary['risk_pct']:.1f}% of revenue"
        )
    with col3:
        st.metric("Annualized Risk Exposure", format_number_short(summary['total_at_risk_annualized']))
    
    # Risk by category
    st.markdown("### Risk Breakdown by Category")
    
    risk_df = pd.DataFrame({
        'Risk Category': list(risk['by_category'].keys()),
        'Amount at Risk': list(risk['by_category'].values())
    })
    risk_df = risk_df.sort_values('Amount at Risk', ascending=True)
    
    fig = px.bar(
        risk_df, y='Risk Category', x='Amount at Risk',
        orientation='h',
        color='Amount at Risk',
        color_continuous_scale=['#059669', '#D97706', '#ef4444']
    )
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed risk analysis
    st.markdown("### Risk Deep Dive")
    
    risk_tab1, risk_tab2, risk_tab3, risk_tab4 = st.tabs([
        "🏭 Supplier Risk", "📦 Stockout Risk", "📉 Margin Risk", "🎯 Concentration"
    ])
    
    with risk_tab1:
        supplier_risk = risk['details']['supplier_disruption']
        st.markdown(f"**Total Supplier Risk:** {format_currency(supplier_risk['total_at_risk'])}")
        
        if supplier_risk['top_risks']:
            st.dataframe(
                pd.DataFrame(supplier_risk['top_risks']),
                use_container_width=True,
                hide_index=True
            )
    
    with risk_tab2:
        stockout_risk = risk['details']['stockout']
        st.markdown(f"**Total Stockout Risk:** {format_currency(stockout_risk['total_at_risk'])}")
        st.markdown(f"**Products at Risk:** {stockout_risk['products_at_risk']}")
        
        if stockout_risk['top_risks']:
            st.dataframe(
                pd.DataFrame(stockout_risk['top_risks']),
                use_container_width=True,
                hide_index=True
            )
    
    with risk_tab3:
        margin_risk = risk['details']['margin_erosion']
        st.markdown(f"**Total Margin Risk:** {format_currency(margin_risk['total_at_risk'])}")
        st.markdown(f"**Products with Low Margin:** {margin_risk['products_affected']}")
        
        if margin_risk['top_risks']:
            st.dataframe(
                pd.DataFrame(margin_risk['top_risks']),
                use_container_width=True,
                hide_index=True
            )
    
    with risk_tab4:
        conc_risk = risk['details']['concentration']
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Product Concentration", f"{conc_risk['product_concentration_pct']:.1f}%",
                     delta="Top 10 products")
        with col2:
            st.metric("Store Concentration", f"{conc_risk['store_concentration_pct']:.1f}%",
                     delta="Top store")
        with col3:
            st.metric("Supplier Concentration", f"{conc_risk['supplier_concentration_pct']:.1f}%",
                     delta="Top 3 suppliers")
        
        if conc_risk['product_concentration_pct'] > 30:
            st.warning("⚠️ High product concentration detected. Diversification recommended.")
    
    create_explanation_box(
        "Understanding Revenue at Risk",
        """<b>Supplier Disruption Risk:</b> Revenue exposed due to unreliable suppliers 
        (based on delivery performance).<br><br>
        <b>Stockout Risk:</b> Potential lost sales from products with < 7 days inventory.<br><br>
        <b>Margin Erosion Risk:</b> Gross profit gap from products below 15% target margin.<br><br>
        <b>Concentration Risk:</b> Over-reliance on top products/stores/suppliers (threshold: 20%).<br><br>
        <b>Total Risk</b> is the sum of all risk categories, representing maximum exposure.""",
        "⚠️"
    )


def _render_sss_analysis(data: Dict[str, pd.DataFrame]):
    """Render same-store sales growth analysis"""
    st.subheader("📊 Same-Store Sales (SSS) Growth Analysis")
    
    with st.spinner("Calculating same-store sales..."):
        sss = same_store_sales_growth(data)
    
    # Overall SSS
    overall = sss['overall_sss']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        delta_color = "normal" if overall >= 0 else "inverse"
        st.metric(
            "Company SSS Growth (YoY)",
            f"{overall:+.1f}%",
            delta="Healthy" if overall > 3 else ("Flat" if overall > 0 else "Declining")
        )
    with col2:
        if len(sss['insights']['top_performers']) > 0:
            top = sss['insights']['top_performers'][0]
            st.metric("Top Performing Store", top.get('store_name', 'N/A'), 
                     delta=f"{top.get('sss_pct', 0):+.1f}%")
    with col3:
        st.metric("Strongest Region", sss['insights']['strongest_region'])
    
    # Regional SSS comparison
    st.markdown("### SSS by Region")
    
    if len(sss['by_region']) > 0:
        region_df = sss['by_region'].copy()
        region_df['sss_pct'] = region_df['sss_pct'].round(1)
        
        fig = px.bar(
            region_df.sort_values('sss_pct', ascending=True),
            x='sss_pct', y='region',
            orientation='h',
            color='sss_pct',
            color_continuous_scale=['#ef4444', '#D97706', '#059669']
        )
        fig.add_vline(x=0, line_dash="dash", line_color="white")
        fig.update_layout(**get_plotly_layout())
        fig.update_layout(xaxis_title="Same-Store Sales Growth %", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    # Store-level SSS
    st.markdown("### SSS by Store")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 🏆 Top Performers")
        if len(sss['by_store']) > 0:
            top_stores = sss['by_store'].head(5)[['store_name', 'region', 'sss_pct']].copy()
            top_stores['sss_pct'] = top_stores['sss_pct'].apply(lambda x: f"{x:+.1f}%")
            top_stores.columns = ['Store', 'Region', 'SSS Growth']
            st.dataframe(top_stores, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("#### ⚠️ Underperformers")
        if len(sss['by_store']) > 0:
            bottom_stores = sss['by_store'].tail(5)[['store_name', 'region', 'sss_pct']].copy()
            bottom_stores['sss_pct'] = bottom_stores['sss_pct'].apply(lambda x: f"{x:+.1f}%")
            bottom_stores.columns = ['Store', 'Region', 'SSS Growth']
            st.dataframe(bottom_stores, use_container_width=True, hide_index=True)
    
    # SSS Forecast
    st.markdown("### SSS Forecast (Next 6 Months)")
    
    if len(sss['forecast']) > 0:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=sss['forecast']['month_ahead'],
            y=sss['forecast']['forecasted_sss_pct'],
            mode='lines+markers',
            name='Forecasted SSS',
            line=dict(color=Theme.ACCENT_BLUE, width=2)
        ))
        fig2.add_hline(y=3, line_dash="dash", line_color=Theme.ACCENT_GREEN,
                      annotation_text="Industry Benchmark (3%)")
        fig2.update_layout(**get_plotly_layout())
        fig2.update_layout(xaxis_title="Months Ahead", yaxis_title="SSS Growth %")
        st.plotly_chart(fig2, use_container_width=True)
    
    create_explanation_box(
        "Understanding Same-Store Sales",
        """<b>Same-Store Sales (SSS)</b> measures organic growth by comparing 
        revenue from stores open at least 12 months.<br><br>
        <b>Why it matters:</b> SSS removes the effect of new store openings, 
        showing true operational performance.<br><br>
        <b>Benchmarks:</b><br>
        • > 5%: Excellent growth<br>
        • 3-5%: Healthy growth<br>
        • 0-3%: Moderate<br>
        • < 0%: Declining (requires action)<br><br>
        <b>Note:</b> This POC treats all stores as comparable. In production, 
        filter to stores open > 12 months.""",
        "📊"
    )


def _render_strategic_scenarios(data: Dict[str, pd.DataFrame]):
    """Render strategic scenario overview for CEO"""
    st.subheader("🎯 Strategic Scenario Planning")
    
    with st.spinner("Generating strategic scenarios..."):
        forecast = scenario_pnl_forecast(data, horizon_months=12)
    
    # Executive summary cards
    st.markdown("### 12-Month Outlook")
    
    base = forecast['scenarios']['base']
    upside = forecast['scenarios']['upside']
    downside = forecast['scenarios']['downside']
    stress = forecast['scenarios']['stress']
    
    # Visual comparison
    fig = go.Figure()
    
    scenarios = ['Stress', 'Downside', 'Base', 'Upside']
    revenues = [
        stress['annual_revenue'],
        downside['annual_revenue'],
        base['annual_revenue'],
        upside['annual_revenue']
    ]
    ebitdas = [
        stress['annual_ebitda'],
        downside['annual_ebitda'],
        base['annual_ebitda'],
        upside['annual_ebitda']
    ]
    
    fig.add_trace(go.Bar(name='Revenue', x=scenarios, y=revenues, marker_color=Theme.ACCENT_BLUE))
    fig.add_trace(go.Bar(name='EBITDA', x=scenarios, y=ebitdas, marker_color=Theme.ACCENT_GREEN))
    
    fig.update_layout(**get_plotly_layout())
    fig.update_layout(barmode='group', yaxis_title="$ Amount")
    st.plotly_chart(fig, use_container_width=True)
    
    # Key strategic metrics
    st.markdown("### Strategic Decision Metrics")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        risk_reward = forecast['summary']['risk_reward_ratio']
        st.metric(
            "Risk/Reward Ratio",
            f"{risk_reward:.2f}x",
            delta="Favorable" if risk_reward > 1 else "Unfavorable"
        )
    with col2:
        downside_pct = (base['annual_revenue'] - stress['annual_revenue']) / base['annual_revenue'] * 100
        st.metric("Maximum Downside", f"{downside_pct:.1f}%", delta="vs Base")
    with col3:
        upside_pct = (upside['annual_revenue'] - base['annual_revenue']) / base['annual_revenue'] * 100
        st.metric("Upside Potential", f"+{upside_pct:.1f}%", delta="vs Base")
    
    create_recommendation([
        {"title": "Prepare Contingency Plans",
         "desc": f"Document actions for each scenario. Stress test triggers: Revenue < ${stress['annual_revenue']/12:,.0f}/month.",
         "impact": "Reduce reaction time by 50% during downturn"},
        {"title": "Capture Upside Opportunities",
         "desc": "Invest in high-performing regions and categories to maximize upside scenario probability.",
         "impact": f"Additional ${upside['annual_revenue'] - base['annual_revenue']:,.0f} in potential revenue"},
        {"title": "Monitor Leading Indicators",
         "desc": "Track weekly SSS, inventory turns, and supplier performance as early warning signals.",
         "impact": "2-4 week advance notice of scenario shifts"}
    ], priority="high")


def _render_risk_overview(data: Dict[str, pd.DataFrame]):
    """Render risk overview for CEO"""
    st.subheader("🔍 Enterprise Risk Overview")
    
    with st.spinner("Analyzing enterprise risks..."):
        risk = revenue_at_risk_analysis(data)
        sss = same_store_sales_growth(data)
    
    # Risk dashboard
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Revenue Risk Exposure")
        
        # Pie chart of risk categories
        risk_df = pd.DataFrame({
            'Category': list(risk['by_category'].keys()),
            'Amount': list(risk['by_category'].values())
        })
        
        fig = px.pie(
            risk_df, values='Amount', names='Category',
            color_discrete_sequence=[Theme.ACCENT_RED, Theme.ACCENT_ORANGE, 
                                    Theme.ACCENT_BLUE, Theme.TEXT_SECONDARY]
        )
        fig.update_layout(**get_plotly_layout())
        st.plotly_chart(fig, use_container_width=True)
        
        total_risk = risk['summary']['total_at_risk']
        risk_pct = risk['summary']['risk_pct']
        st.error(f"**Total Revenue at Risk:** {format_currency(total_risk)} ({risk_pct:.1f}% of 90-day revenue)")
    
    with col2:
        st.markdown("### Performance Heat Map")
        
        # Store performance overview
        if len(sss['by_store']) > 0:
            store_perf = sss['by_store'].copy()
            store_perf['status'] = store_perf['sss_pct'].apply(
                lambda x: '🟢 Growing' if x > 3 else ('🟡 Flat' if x > 0 else '🔴 Declining')
            )
            
            status_counts = store_perf['status'].value_counts()
            st.write(f"**Growing Stores:** {status_counts.get('🟢 Growing', 0)}")
            st.write(f"**Flat Stores:** {status_counts.get('🟡 Flat', 0)}")
            st.write(f"**Declining Stores:** {status_counts.get('🔴 Declining', 0)}")
            
            # Regional summary
            st.markdown("#### Regional Performance")
            if len(sss['by_region']) > 0:
                for _, row in sss['by_region'].iterrows():
                    icon = "🟢" if row['sss_pct'] > 3 else ("🟡" if row['sss_pct'] > 0 else "🔴")
                    st.write(f"{icon} **{row['region']}:** {row['sss_pct']:+.1f}%")
    
    # Risk mitigation priorities
    st.markdown("### Risk Mitigation Priorities")
    
    risk_items = [
        {"risk": "Supplier Disruption", "amount": risk['details']['supplier_disruption']['total_at_risk'],
         "action": "Dual-source critical suppliers"},
        {"risk": "Stockout Risk", "amount": risk['details']['stockout']['total_at_risk'],
         "action": "Expedite orders for critical SKUs"},
        {"risk": "Margin Erosion", "amount": risk['details']['margin_erosion']['total_at_risk'],
         "action": "Review pricing on low-margin items"},
        {"risk": "Concentration", "amount": risk['details']['concentration']['total_at_risk'],
         "action": "Diversify product/supplier mix"}
    ]
    
    risk_items = sorted(risk_items, key=lambda x: x['amount'], reverse=True)
    
    for item in risk_items:
        if item['amount'] > 0:
            st.markdown(f"""
            <div style="background: {Theme.SURFACE}; padding: 10px; border-radius: 5px; margin: 5px 0;
                        border-left: 3px solid {Theme.ACCENT_ORANGE};">
                <strong>{item['risk']}</strong>: {format_currency(item['amount'])} at risk<br>
                <span style="color: {Theme.TEXT_SECONDARY};">Action: {item['action']}</span>
            </div>
            """, unsafe_allow_html=True)

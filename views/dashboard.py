"""
GrandMarket Analytics Platform - Dashboard Page
Main executive dashboard with KPIs, alerts, and overview charts.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict
import pandas as pd

from config.settings import Theme
from analytics import get_kpis, get_inventory_risk, AlertSystem
from components import (
    create_page_header, create_metric_card, create_alert_badge,
    create_explanation_box, create_recommendation, get_plotly_layout,
    format_number_short
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the main dashboard page"""
    create_page_header(
        "Executive Dashboard",
        f"{datetime.now().strftime('%B %d, %Y')} | Real-time operational analytics",
        "📊"
    )
    
    # KPIs
    kpis = get_kpis(data)
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.markdown(create_metric_card(
            "Revenue (30d)",
            f"${kpis['revenue']['value']:,.0f}",
            kpis['revenue']['change']
        ), unsafe_allow_html=True)
    
    with col2:
        st.markdown(create_metric_card(
            "Gross Profit",
            f"${kpis['gross_profit']['value']:,.0f}",
            kpis['gross_profit']['change']
        ), unsafe_allow_html=True)
    
    with col3:
        st.markdown(create_metric_card(
            "Margin %",
            f"{kpis['margin_pct']['value']:.1f}%",
            kpis['margin_pct']['change']
        ), unsafe_allow_html=True)
    
    with col4:
        st.markdown(create_metric_card(
            "Units Sold",
            f"{kpis['units']['value']:,.0f}",
            kpis['units']['change']
        ), unsafe_allow_html=True)
    
    with col5:
        st.markdown(create_metric_card(
            "Transactions",
            f"{kpis['transactions']['value']:,.0f}",
            kpis['transactions']['change']
        ), unsafe_allow_html=True)
    
    with col6:
        st.markdown(create_metric_card(
            "Avg Basket",
            f"${kpis['avg_basket']['value']:.2f}",
            kpis['avg_basket']['change']
        ), unsafe_allow_html=True)
    
    # Explanation box for KPIs
    margin = kpis['margin_pct']['value']
    revenue = kpis['revenue']['value']
    create_explanation_box(
        "Understanding Your Key Metrics",
        f"""<b>Revenue ({format_number_short(revenue)}):</b> Total sales for the last 30 days. 
        {'Strong growth indicates increased market demand.' if kpis['revenue']['change'] > 0 else 'Decline requires investigation.'}<br><br>
        <b>Margin ({margin:.1f}%):</b> Your gross margin is {'healthy and above industry benchmark of 25%.' if margin > 25 else 'below the 25% industry benchmark - review pricing strategy.'}<br><br>
        <b>Avg Basket (${kpis['avg_basket']['value']:.2f}):</b> Average transaction value. 
        {'Growing basket size indicates effective upselling.' if kpis['avg_basket']['change'] > 0 else 'Consider cross-selling initiatives to increase basket size.'}""",
        "📊"
    )
    
    st.markdown("---")
    
    # Active Alerts and Sales Trend side by side
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Sales Trend (90 Days)")
        sales = data['sales']
        today = sales['date'].max()
        recent = sales[sales['date'] > today - timedelta(days=90)]
        daily_rev = recent.groupby('date')['revenue'].sum().reset_index()
        
        # Add 7-day moving average
        daily_rev['MA7'] = daily_rev['revenue'].rolling(window=7, min_periods=1).mean()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_rev['date'], y=daily_rev['revenue'],
            mode='lines', name='Daily Sales',
            line=dict(color=Theme.TEXT_MUTED, width=1)
        ))
        fig.add_trace(go.Scatter(
            x=daily_rev['date'], y=daily_rev['MA7'],
            mode='lines', name='7-Day Average',
            line=dict(color=Theme.ACCENT_BLUE, width=3)
        ))
        fig.update_layout(**get_plotly_layout())
        st.plotly_chart(fig, use_container_width=True)
        
        create_explanation_box(
            "Sales Trend Analysis",
            """The <b>7-day moving average</b> (blue line) smooths daily fluctuations to reveal the underlying trend. 
            This helps identify momentum and seasonal patterns. Look for consistent upward/downward movements 
            rather than daily noise.""",
            "📈"
        )
    
    with col2:
        st.subheader("🚨 Active Alerts")
        alert_system = AlertSystem(data)
        alerts = alert_system.check_all_alerts()
        
        if alerts:
            for alert in sorted(alerts, key=lambda x: {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}[x.severity])[:5]:
                st.markdown(create_alert_badge(alert.severity, alert.message), unsafe_allow_html=True)
        else:
            st.success("✅ No active alerts")
        
        st.subheader("📦 Inventory Risk")
        inv_risk = get_inventory_risk(data)
        risk_counts = inv_risk['risk_tier'].value_counts()
        
        for tier in ['Critical', 'High', 'Medium']:
            count = risk_counts.get(tier, 0)
            if count > 0:
                color = Theme.ACCENT_RED if tier == 'Critical' else Theme.ACCENT_ORANGE if tier == 'High' else Theme.ACCENT_BLUE
                st.markdown(f"<span style='color: {color}; font-weight: bold;'>{tier}:</span> {count} items", unsafe_allow_html=True)
    
    # Recommendations
    create_recommendation([
        {"title": "Address Delivery Performance",
         "desc": "Focus on suppliers with worst on-time rates. Consider penalty clauses or alternative suppliers.",
         "impact": "$50K-$100K saved annually from reduced stockouts"},
        {"title": "Optimize Fast-Moving Inventory",
         "desc": "Increase stock levels for top 20% products to capture demand and reduce stockouts.",
         "impact": "$150K-$250K additional revenue from improved availability"},
        {"title": "Review Slow-Moving Items",
         "desc": "Identify products with less than 1 turn per month. Consider markdowns or discontinuation.",
         "impact": "$75K-$125K freed up in working capital"}
    ], priority="high")

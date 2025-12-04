"""
GrandMarket Analytics Platform - Cash Flow Page
Cash flow forecasting with AR/AP timing and projections.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from typing import Dict

from config.settings import Theme
from analytics import cash_flow_forecast
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout, format_currency, format_number_short
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the cash flow forecasting page"""
    create_page_header(
        "Cash Flow Forecasting",
        "90-day projection with accounts receivable and payable timing",
        "💰"
    )
    
    # Generate forecast
    cf_data = cash_flow_forecast(data, horizon=90)
    summary = cf_data['summary']
    forecast = cf_data['forecast']
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Starting Cash", format_currency(summary['starting_cash']))
    with col2:
        st.metric("Projected Revenue", format_number_short(summary['projected_revenue']))
    with col3:
        st.metric("Ending Cash", format_currency(summary['ending_cash']))
    with col4:
        min_cash = summary['minimum_cash']
        st.metric(
            "Minimum Cash",
            format_currency(min_cash),
            delta=f"{'⚠️ Low' if min_cash < 100000 else '✓ Safe'}"
        )
    
    tab1, tab2, tab3 = st.tabs([
        "📈 Cash Balance Projection",
        "📊 Daily Cash Flow",
        "📋 Forecast Details"
    ])
    
    with tab1:
        _render_balance_tab(forecast, summary)
    
    with tab2:
        _render_daily_flow_tab(forecast)
    
    with tab3:
        _render_details_tab(forecast, summary)


def _render_balance_tab(forecast: pd.DataFrame, summary: Dict):
    """Render cash balance projection tab"""
    st.subheader("90-Day Cash Balance Projection")
    
    fig = go.Figure()
    
    # Cash balance line
    fig.add_trace(go.Scatter(
        x=forecast['date'],
        y=forecast['cash_balance'],
        mode='lines',
        name='Cash Balance',
        line=dict(color=Theme.ACCENT_BLUE, width=3),
        fill='tozeroy',
        fillcolor='rgba(30, 64, 175, 0.2)'
    ))
    
    # Minimum threshold line
    fig.add_hline(
        y=100000,
        line_dash="dash",
        line_color=Theme.ACCENT_ORANGE,
        annotation_text="Minimum Threshold ($100K)"
    )
    
    fig.update_layout(**get_plotly_layout())
    fig.update_layout(
        yaxis_title="Cash Balance ($)",
        xaxis_title="Date"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    create_explanation_box(
        "Cash Flow Methodology",
        """<b>Cash Inflows:</b><br>
        • <b>70%</b> of revenue collected immediately (cash/card sales)<br>
        • <b>30%</b> collected as AR with 15-day lag<br><br>
        <b>Cash Outflows:</b><br>
        • <b>90%</b> of COGS paid through accounts payable<br><br>
        <b>Minimum Threshold:</b> $100,000 recommended for operational buffer""",
        "💰"
    )


def _render_daily_flow_tab(forecast: pd.DataFrame):
    """Render daily cash flow tab"""
    st.subheader("Daily Cash Inflows vs Outflows")
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=forecast['date'],
        y=forecast['total_cash_in'],
        name='Cash In',
        marker_color=Theme.ACCENT_GREEN
    ))
    
    fig.add_trace(go.Bar(
        x=forecast['date'],
        y=-forecast['cogs_cash_out'],
        name='Cash Out',
        marker_color=Theme.ACCENT_RED
    ))
    
    fig.update_layout(**get_plotly_layout())
    fig.update_layout(
        barmode='relative',
        yaxis_title="Amount ($)",
        xaxis_title="Date"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Weekly aggregation
    st.subheader("Weekly Summary")
    forecast['week'] = pd.to_datetime(forecast['date']).dt.isocalendar().week
    weekly = forecast.groupby('week').agg({
        'total_cash_in': 'sum',
        'cogs_cash_out': 'sum',
        'net_cash_flow': 'sum'
    }).reset_index()
    weekly.columns = ['Week', 'Cash In', 'Cash Out', 'Net Flow']
    
    st.dataframe(
        weekly.round(0),
        use_container_width=True,
        hide_index=True
    )


def _render_details_tab(forecast: pd.DataFrame, summary: Dict):
    """Render forecast details tab"""
    st.subheader("Forecast Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Cash Flow Components")
        components = pd.DataFrame({
            'Component': ['Projected Revenue', 'Total Cash In', 'Total Cash Out', 'Net Cash Flow'],
            'Amount': [
                summary['projected_revenue'],
                summary['total_cash_in'],
                summary['total_cash_out'],
                summary['total_cash_in'] - summary['total_cash_out']
            ]
        })
        components['Amount'] = components['Amount'].apply(lambda x: f"${x:,.0f}")
        st.dataframe(components, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("### Key Dates")
        
        # Find minimum cash date
        min_idx = forecast['cash_balance'].idxmin()
        min_date = forecast.loc[min_idx, 'date']
        min_balance = forecast.loc[min_idx, 'cash_balance']
        
        st.info(f"📉 **Lowest Cash Point:** {min_date.strftime('%B %d, %Y')} at ${min_balance:,.0f}")
        
        # Find days below threshold
        below_threshold = forecast[forecast['cash_balance'] < 100000]
        if len(below_threshold) > 0:
            st.warning(f"⚠️ **Days Below $100K Threshold:** {len(below_threshold)}")
        else:
            st.success("✅ Cash stays above minimum threshold throughout forecast")
    
    st.markdown("### Daily Forecast Data")
    display_cols = ['date', 'projected_revenue', 'cash_sales', 'ar_collected', 
                    'cogs_cash_out', 'net_cash_flow', 'cash_balance']
    st.dataframe(
        forecast[display_cols].head(30).round(0),
        use_container_width=True,
        hide_index=True
    )
    
    create_recommendation([
        {"title": "Optimize AR Collection",
         "desc": "Reduce AR collection days from 15 to 10 through early payment discounts.",
         "impact": f"Improve cash position by ${summary['projected_revenue'] * 0.30 * (5/365):,.0f}"},
        {"title": "Negotiate Extended AP Terms",
         "desc": "Extend payment terms with key suppliers from Net 30 to Net 45.",
         "impact": "Improve working capital by 15-20%"},
        {"title": "Establish Credit Line",
         "desc": "Secure revolving credit facility for seasonal cash needs.",
         "impact": "Eliminate stockout risk during low-cash periods"}
    ], priority="medium")

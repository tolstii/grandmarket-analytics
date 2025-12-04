"""
GrandMarket Analytics Platform - Promotions Page
Promotion ROI analysis, lift tracking, and performance comparison.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Dict

from analytics import promotion_roi_analysis
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the promotions analysis page"""
    create_page_header(
        "Promotion Performance & ROI",
        "Campaign effectiveness analysis and lift tracking",
        "🎯"
    )
    
    promo_data = promotion_roi_analysis(data)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Promotions", promo_data['total_promos'])
    with col2:
        st.metric("Avg Lift %", f"{promo_data['avg_lift']:.1f}%")
    with col3:
        st.metric("Avg ROI %", f"{promo_data['avg_roi']:.1f}%")
    with col4:
        st.metric("Underperformers", promo_data['underperformer_count'])
    
    tab1, tab2, tab3 = st.tabs([
        "📊 ROI by Type",
        "📈 Lift Analysis",
        "🏆 Top Performers"
    ])
    
    with tab1:
        _render_roi_tab(promo_data)
    
    with tab2:
        _render_lift_tab(promo_data)
    
    with tab3:
        _render_performers_tab(promo_data)


def _render_roi_tab(promo_data: Dict):
    """Render ROI by promotion type tab"""
    st.subheader("ROI by Promotion Type")
    
    by_type = promo_data['by_type']
    
    fig = px.bar(
        by_type,
        x='promo_type',
        y='avg_roi',
        color='avg_roi',
        color_continuous_scale=['#ef4444', '#D97706', '#059669'],
        labels={'avg_roi': 'Average ROI %', 'promo_type': 'Promotion Type'}
    )
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    create_explanation_box(
        "ROI Calculation",
        """<b>ROI Formula:</b> (Incremental Revenue - Discount Cost) / Discount Cost × 100<br><br>
        <b>Positive ROI:</b> Promotion generated more revenue than discount cost<br>
        <b>Negative ROI:</b> Discount cost exceeded incremental revenue gain<br><br>
        <b>Best Practices:</b><br>
        • BOGO: Best for clearing inventory (50-70% lift)<br>
        • Percent Off: Best for price-sensitive categories<br>
        • Bundle: Best for cross-selling<br>
        • Clearance: Best for dead stock liquidation""",
        "💰"
    )
    
    st.dataframe(
        by_type[['promo_type', 'count', 'avg_expected_lift', 'avg_actual_lift', 
                 'avg_lift_achievement', 'avg_roi']].round(1),
        use_container_width=True,
        hide_index=True
    )


def _render_lift_tab(promo_data: Dict):
    """Render lift analysis tab"""
    st.subheader("Expected vs Actual Lift")
    
    promos = promo_data['promos']
    
    fig = px.scatter(
        promos,
        x='expected_lift_pct',
        y='actual_lift_pct',
        color='promo_type',
        size='discount_pct',
        hover_data=['product_name', 'roi_pct'],
        labels={
            'expected_lift_pct': 'Expected Lift %',
            'actual_lift_pct': 'Actual Lift %',
            'discount_pct': 'Discount %'
        }
    )
    
    # Add reference line (perfect prediction)
    max_val = max(promos['expected_lift_pct'].max(), promos['actual_lift_pct'].max())
    fig.add_trace(go.Scatter(
        x=[0, max_val],
        y=[0, max_val],
        mode='lines',
        name='Perfect Prediction',
        line=dict(color='gray', dash='dash')
    ))
    
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    create_explanation_box(
        "Lift Achievement Analysis",
        """<b>Above the line:</b> Promotion exceeded expectations<br>
        <b>Below the line:</b> Promotion underperformed<br><br>
        <b>Lift Achievement:</b> (Actual Lift / Expected Lift) × 100<br>
        • <b>> 100%:</b> Over-performer<br>
        • <b>80-100%:</b> On target<br>
        • <b>< 80%:</b> Underperformer - review strategy""",
        "📈"
    )


def _render_performers_tab(promo_data: Dict):
    """Render top/bottom performers tab"""
    promos = promo_data['promos']
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Top Performers (by ROI)")
        top = promos.nlargest(10, 'roi_pct')
        st.dataframe(
            top[['product_name', 'promo_type', 'discount_pct', 
                 'actual_lift_pct', 'roi_pct']].round(1),
            use_container_width=True,
            hide_index=True
        )
    
    with col2:
        st.subheader("⚠️ Underperformers")
        under = promo_data['underperformers']
        if len(under) > 0:
            st.dataframe(
                under[['product_name', 'promo_type', 'discount_pct',
                       'expected_lift_pct', 'actual_lift_pct', 'lift_achievement']].head(10).round(1),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No underperformers detected")
    
    create_recommendation([
        {"title": "Double Down on High-ROI Promotions",
         "desc": "Replicate successful promotion strategies across similar products.",
         "impact": "15-25% improvement in promotional effectiveness"},
        {"title": "Retire Underperforming Promotions",
         "desc": "Promotions with < 80% lift achievement should be discontinued or restructured.",
         "impact": "Redirect 10-15% of promo budget to better-performing campaigns"},
        {"title": "Optimize Discount Depth",
         "desc": "Test different discount levels to find optimal price elasticity point.",
         "impact": "5-10% margin improvement through smarter discounting"}
    ], priority="medium")

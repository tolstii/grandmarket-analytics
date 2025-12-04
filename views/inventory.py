"""
GrandMarket Analytics Platform - Inventory Page
ABC/XYZ classification, reorder recommendations, dead stock analysis, turnover.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import Dict

from config.settings import Theme
from analytics import (
    abc_xyz_analysis, get_reorder_recommendations,
    dead_stock_analysis, get_inventory_turnover
)
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout, format_currency
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the inventory management page"""
    create_page_header(
        "Inventory Intelligence",
        "ABC/XYZ classification, reorder optimization, and dead stock management",
        "📦"
    )
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 ABC/XYZ Classification",
        "🔄 Reorder Recommendations",
        "📉 Dead Stock Analysis",
        "🔃 Turnover Analysis"
    ])
    
    with tab1:
        _render_abc_xyz_tab(data)
    
    with tab2:
        _render_reorder_tab(data)
    
    with tab3:
        _render_dead_stock_tab(data)
    
    with tab4:
        _render_turnover_tab(data)


def _render_abc_xyz_tab(data: Dict[str, pd.DataFrame]):
    """Render ABC/XYZ classification tab"""
    st.subheader("ABC/XYZ Inventory Matrix")
    abc_xyz = abc_xyz_analysis(data)
    
    # Create matrix heatmap
    matrix_data = abc_xyz.groupby('abc_xyz').size().reset_index(name='count')
    
    abc_classes = ['A', 'B', 'C']
    xyz_classes = ['X', 'Y', 'Z']
    matrix = pd.DataFrame(index=abc_classes, columns=xyz_classes, data=0)
    
    for _, row in matrix_data.iterrows():
        abc = row['abc_xyz'][0]
        xyz = row['abc_xyz'][1]
        matrix.loc[abc, xyz] = row['count']
    
    fig = px.imshow(
        matrix.values,
        labels=dict(x="Demand Variability (XYZ)", y="Revenue Contribution (ABC)", color="Products"),
        x=xyz_classes,
        y=abc_classes,
        color_continuous_scale=['#1a1a1a', '#1E40AF', '#059669'],
        text_auto=True
    )
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    create_explanation_box(
        "ABC/XYZ Classification Strategy",
        """<b>ABC Classification (Revenue):</b><br>
        • <b>A Items:</b> Top 20% products = 80% revenue → Tight control, high service level<br>
        • <b>B Items:</b> Middle 30% = 15% revenue → Standard management<br>
        • <b>C Items:</b> Bottom 50% = 5% revenue → Simplified processes<br><br>
        <b>XYZ Classification (Variability):</b><br>
        • <b>X:</b> CV < 0.5 → Stable demand, easy to forecast<br>
        • <b>Y:</b> CV 0.5-1.0 → Variable demand, needs attention<br>
        • <b>Z:</b> CV > 1.0 → Unpredictable, hard to forecast""",
        "📊"
    )
    
    # Show top items
    st.subheader("Product Classification Details")
    display_cols = ['sku', 'product_name', 'abc_class', 'xyz_class', 'abc_xyz', 'revenue', 'qty']
    st.dataframe(
        abc_xyz[display_cols].head(50),
        use_container_width=True,
        hide_index=True
    )


def _render_reorder_tab(data: Dict[str, pd.DataFrame]):
    """Render reorder recommendations tab"""
    st.subheader("EOQ-Based Reorder Recommendations")
    
    reorder = get_reorder_recommendations(data)
    
    if len(reorder) > 0:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Items Needing Reorder", len(reorder))
        with col2:
            st.metric("Total Order Value", f"${reorder['order_value'].sum():,.0f}")
        with col3:
            critical = len(reorder[reorder['days_of_supply'] < 7])
            st.metric("Critical (< 7 days)", critical)
        
        create_explanation_box(
            "EOQ Formula",
            """<b>Economic Order Quantity</b> = √(2 × Annual Demand × Order Cost / Holding Cost)<br><br>
            • <b>Order Cost:</b> $50 per order<br>
            • <b>Holding Cost:</b> 25% of unit cost per year<br>
            • <b>Safety Stock:</b> 2× standard deviation of demand""",
            "📦"
        )
        
        display_cols = ['sku', 'product_name', 'on_hand_qty', 'days_of_supply', 'eoq', 'order_value']
        st.dataframe(
            reorder[display_cols].head(30),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("✅ No items currently need reordering")


def _render_dead_stock_tab(data: Dict[str, pd.DataFrame]):
    """Render dead stock analysis tab"""
    st.subheader("Dead Stock Recovery")
    
    dead = dead_stock_analysis(data)
    
    if len(dead) > 0:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Dead Stock Items", len(dead))
        with col2:
            st.metric("Inventory Value", f"${dead['inventory_value'].sum():,.0f}")
        with col3:
            st.metric("Recovery Potential", f"${dead['recovery_value'].sum():,.0f}")
        
        create_explanation_box(
            "Markdown Strategy",
            """<b>Perishable (< 30 days shelf life):</b> 50% markdown → Clear immediately<br>
            <b>Short shelf life (< 90 days):</b> 35% markdown → Deep discount<br>
            <b>High value (> $1,000):</b> 25% markdown → Bundle promotions<br>
            <b>Standard:</b> 20% markdown → Regular clearance""",
            "📉"
        )
        
        display_cols = ['sku', 'product_name', 'on_hand_qty', 'inventory_value', 
                        'strategy', 'markdown_pct', 'recovery_value']
        st.dataframe(
            dead[display_cols].head(30),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("✅ No dead stock identified")


def _render_turnover_tab(data: Dict[str, pd.DataFrame]):
    """Render turnover analysis tab"""
    st.subheader("Inventory Turnover by Category")
    
    turnover = get_inventory_turnover(data)
    
    fig = px.bar(
        turnover,
        x='category',
        y='turnover',
        color='turnover',
        color_continuous_scale=['#ef4444', '#D97706', '#059669'],
        labels={'turnover': 'Annual Turns', 'category': 'Category'}
    )
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    create_explanation_box(
        "Turnover Benchmarks",
        """<b>Excellent:</b> > 6 turns/year → Efficient, consider increasing stock<br>
        <b>Good:</b> 4-6 turns/year → Healthy balance<br>
        <b>Fair:</b> 2-4 turns/year → Review assortment<br>
        <b>Poor:</b> < 2 turns/year → Consider discontinuation""",
        "🔃"
    )
    
    create_recommendation([
        {"title": "Improve Slow-Turning Categories",
         "desc": "Categories with fewer than 3 turns need immediate attention.",
         "impact": "Free up 20-30% of tied-up capital"},
        {"title": "Optimize High-Turn Categories",
         "desc": "Categories with 6+ turns may be understocked.",
         "impact": "5-10% revenue increase from improved availability"}
    ], priority="medium")

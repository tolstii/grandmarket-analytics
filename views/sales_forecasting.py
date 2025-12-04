"""
GrandMarket Analytics Platform - Sales & Forecasting Page
Demand forecasting, product segmentation, and forecast accuracy tracking.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict

from config.settings import Theme
from analytics import (
    forecast_demand_sku, forecast_demand_by_category,
    get_product_segmentation, get_forecast_accuracy_metrics
)
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the sales and forecasting page"""
    create_page_header(
        "Sales & Demand Forecasting",
        "Multi-method forecasting with product segmentation",
        "📈"
    )
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 SKU Forecast",
        "📈 Category Forecast",
        "🏷️ Product Segmentation",
        "📉 Forecast Accuracy"
    ])
    
    with tab1:
        _render_sku_forecast_tab(data)
    
    with tab2:
        _render_category_forecast_tab(data)
    
    with tab3:
        _render_segmentation_tab(data)
    
    with tab4:
        _render_accuracy_tab(data)


def _render_sku_forecast_tab(data: Dict[str, pd.DataFrame]):
    """Render SKU-level forecast tab"""
    st.subheader("SKU-Level Demand Forecast")
    
    # Forecast horizon selector
    horizon = st.slider("Forecast Horizon (days)", 7, 90, 30)
    
    with st.spinner("Generating SKU forecasts..."):
        sku_forecast = forecast_demand_sku(data, horizon=horizon)
    
    if len(sku_forecast) > 0:
        # Summary metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Products Forecasted", sku_forecast['product_id'].nunique())
        with col2:
            st.metric("Total Forecast Qty", f"{sku_forecast['forecast_qty'].sum():,.0f}")
        with col3:
            st.metric("Forecast Revenue", f"${sku_forecast['forecast_revenue'].sum():,.0f}")
        
        # Product selector
        products = sku_forecast['product_name'].unique()
        selected_product = st.selectbox("Select Product", products[:20])
        
        if selected_product:
            prod_forecast = sku_forecast[sku_forecast['product_name'] == selected_product]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=prod_forecast['forecast_date'],
                y=prod_forecast['forecast_qty'],
                mode='lines',
                name='Forecast',
                line=dict(color=Theme.ACCENT_BLUE, width=2)
            ))
            fig.add_trace(go.Scatter(
                x=prod_forecast['forecast_date'],
                y=prod_forecast['forecast_upper'],
                mode='lines',
                name='Upper Bound',
                line=dict(color=Theme.ACCENT_BLUE, width=1, dash='dash'),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                x=prod_forecast['forecast_date'],
                y=prod_forecast['forecast_lower'],
                mode='lines',
                name='Lower Bound',
                line=dict(color=Theme.ACCENT_BLUE, width=1, dash='dash'),
                fill='tonexty',
                fillcolor='rgba(30, 64, 175, 0.2)',
                showlegend=False
            ))
            fig.update_layout(**get_plotly_layout())
            fig.update_layout(title=f"Demand Forecast: {selected_product}")
            st.plotly_chart(fig, use_container_width=True)
        
        create_explanation_box(
            "SKU Forecasting Methodology",
            """<b>Method:</b> Holt-Winters Exponential Smoothing<br><br>
            <b>Components:</b><br>
            • Level: Base demand<br>
            • Trend: Direction of demand change<br>
            • Seasonality: Weekly patterns<br><br>
            <b>Confidence Intervals:</b> 80% confidence bounds shown as shaded area""",
            "📊"
        )
    else:
        st.warning("Insufficient data for SKU-level forecasting")


def _render_category_forecast_tab(data: Dict[str, pd.DataFrame]):
    """Render category-level forecast tab"""
    st.subheader("Category-Level Demand Forecast")
    
    horizon = st.slider("Forecast Horizon (days)", 7, 90, 30, key="cat_horizon")
    
    with st.spinner("Generating category forecasts..."):
        cat_forecast = forecast_demand_by_category(data, horizon=horizon)
    
    if len(cat_forecast) > 0:
        # Category selector
        categories = cat_forecast['category'].unique()
        selected_cats = st.multiselect("Select Categories", categories, default=list(categories)[:5])
        
        if selected_cats:
            filtered = cat_forecast[cat_forecast['category'].isin(selected_cats)]
            
            # Aggregate by date
            daily_total = filtered.groupby('forecast_date').agg({
                'forecast_qty': 'sum',
                'forecast_revenue': 'sum'
            }).reset_index()
            
            fig = go.Figure()
            for cat in selected_cats:
                cat_data = filtered[filtered['category'] == cat]
                fig.add_trace(go.Scatter(
                    x=cat_data['forecast_date'],
                    y=cat_data['forecast_qty'],
                    mode='lines',
                    name=cat
                ))
            
            fig.update_layout(**get_plotly_layout())
            fig.update_layout(title="Category Demand Forecasts")
            st.plotly_chart(fig, use_container_width=True)
            
            # Summary table
            summary = filtered.groupby('category').agg({
                'forecast_qty': 'sum',
                'forecast_revenue': 'sum'
            }).reset_index()
            summary.columns = ['Category', 'Total Qty', 'Total Revenue']
            summary = summary.sort_values('Total Revenue', ascending=False)
            st.dataframe(summary.round(0), use_container_width=True, hide_index=True)
    else:
        st.warning("Insufficient data for category forecasting")


def _render_segmentation_tab(data: Dict[str, pd.DataFrame]):
    """Render product segmentation tab"""
    st.subheader("Product Segmentation Analysis")
    
    with st.spinner("Analyzing product segments..."):
        segments = get_product_segmentation(data)
    
    if len(segments) > 0:
        # Summary counts
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### Velocity Tier")
            velocity_counts = segments['velocity_tier'].value_counts()
            for tier, count in velocity_counts.items():
                st.write(f"**{tier}:** {count}")
        
        with col2:
            st.markdown("### Lifecycle Stage")
            lifecycle_counts = segments['lifecycle_stage'].value_counts()
            for stage, count in lifecycle_counts.items():
                st.write(f"**{stage}:** {count}")
        
        with col3:
            st.markdown("### Demand Volatility")
            volatility_counts = segments['demand_volatility'].value_counts()
            for vol, count in volatility_counts.items():
                st.write(f"**{vol}:** {count}")
        
        # Scatter plot
        st.subheader("Product Positioning")
        fig = px.scatter(
            segments,
            x='total_qty',
            y='cv',
            color='velocity_tier',
            size='total_revenue',
            hover_data=['sku', 'product_name', 'recommended_method'],
            labels={'total_qty': 'Total Quantity (90d)', 'cv': 'Coefficient of Variation'},
            title="Velocity vs Demand Variability"
        )
        fig.update_layout(**get_plotly_layout())
        st.plotly_chart(fig, use_container_width=True)
        
        # Recommended methods
        st.subheader("Recommended Forecasting Methods")
        method_counts = segments['recommended_method'].value_counts().reset_index()
        method_counts.columns = ['Method', 'Product Count']
        st.dataframe(method_counts, use_container_width=True, hide_index=True)
        
        create_explanation_box(
            "Product Segmentation Criteria",
            """<b>Velocity Tier:</b> Based on sales quantity percentiles<br>
            • Fast (A): Top 20% by volume<br>
            • Medium (B): Middle 30%<br>
            • Slow (C): Bottom 50%<br><br>
            <b>Lifecycle Stage:</b> Based on growth rate and variability<br>
            • New: < 30 days of history<br>
            • Growth: > 15% growth rate<br>
            • Mature: Stable demand<br>
            • Decline: < -15% growth rate<br>
            • Seasonal: High variability (CV > 1.5)<br><br>
            <b>Recommended Method:</b> Auto-selected based on product characteristics""",
            "🏷️"
        )


def _render_accuracy_tab(data: Dict[str, pd.DataFrame]):
    """Render forecast accuracy tab"""
    st.subheader("Forecast Accuracy Metrics")
    
    accuracy = get_forecast_accuracy_metrics(data)
    
    if 'error' in accuracy:
        st.warning(accuracy['error'])
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        mape = accuracy['mape']
        st.metric(
            "MAPE",
            f"{mape:.1f}%",
            delta="Good" if mape < 20 else "Needs Work"
        )
    
    with col2:
        st.metric("MAE", f"${accuracy['mae']:,.0f}")
    
    with col3:
        bias = accuracy['bias_pct']
        st.metric(
            "Bias %",
            f"{bias:+.1f}%",
            delta="Under-forecast" if bias > 0 else "Over-forecast"
        )
    
    with col4:
        hit_rate = accuracy['hit_rate_20pct']
        st.metric(
            "Hit Rate (±20%)",
            f"{hit_rate:.0f}%",
            delta="Good" if hit_rate >= 80 else "Needs Work"
        )
    
    create_explanation_box(
        "Accuracy Metrics Explained",
        """<b>MAPE (Mean Absolute Percentage Error):</b> Average forecast error as % of actual<br>
        • Target: < 20% for daily forecasts<br><br>
        <b>MAE (Mean Absolute Error):</b> Average $ error per day<br><br>
        <b>Bias:</b> Systematic over/under-forecasting tendency<br>
        • Positive = Under-forecasting (actual > forecast)<br>
        • Negative = Over-forecasting (actual < forecast)<br><br>
        <b>Hit Rate:</b> % of forecasts within ±20% of actual<br>
        • Target: > 80%""",
        "📉"
    )
    
    create_recommendation([
        {"title": "Address Forecast Bias",
         "desc": f"Current bias of {accuracy['bias_pct']:+.1f}% indicates systematic {'under' if accuracy['bias_pct'] > 0 else 'over'}-forecasting.",
         "impact": "Reduce stockouts by 10-15% through bias correction"},
        {"title": "Improve High-Variability Products",
         "desc": "Focus on seasonal and promotional products with higher error rates.",
         "impact": "5-10% MAPE improvement through specialized models"},
        {"title": "Increase Forecast Frequency",
         "desc": "Move from weekly to daily forecast updates for fast-moving items.",
         "impact": "15-20% improvement in short-term accuracy"}
    ], priority="high")

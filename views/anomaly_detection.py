"""
GrandMarket Analytics Platform - Anomaly Detection Page
Identify pricing errors, invoice discrepancies, and delivery issues.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import Dict

from config.settings import Theme
from analytics import get_pricing_anomalies
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    get_plotly_layout
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the anomaly detection page"""
    create_page_header(
        "Anomaly Detection & Risk Management",
        "Identify pricing errors, invoice discrepancies, and delivery issues",
        "⚠️"
    )
    
    # Get data for summary metrics
    anomalies = get_pricing_anomalies(data)
    negative = anomalies['negative']
    low = anomalies['low']
    invoices = data['invoices'].copy()
    discrepant = invoices[invoices['discrepancy'].abs() > 10].copy()
    shipments = data['shipments'].copy()
    severely_delayed = shipments[shipments['delay_days'] > 7].copy()
    
    # Summary metrics at top
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Pricing Issues", 
            len(negative) + len(low), 
            delta=f"{len(negative)} critical", 
            delta_color="inverse"
        )
    with col2:
        disc_amount = abs(discrepant['discrepancy'].sum()) if len(discrepant) > 0 else 0
        st.metric("Invoice Discrepancies", len(discrepant), delta=f"${disc_amount:,.0f}")
    with col3:
        st.metric("Delivery Delays (>7d)", len(severely_delayed))
    
    tab1, tab2, tab3 = st.tabs([
        "💰 Pricing Anomalies", 
        "📋 Invoice Anomalies", 
        "🚚 Delivery Anomalies"
    ])
    
    with tab1:
        _render_pricing_anomalies(data, anomalies, negative, low)
    
    with tab2:
        _render_invoice_anomalies(data, discrepant, invoices)
    
    with tab3:
        _render_delivery_anomalies(data, severely_delayed)


def _render_pricing_anomalies(data: Dict, anomalies: Dict, negative: pd.DataFrame, low: pd.DataFrame):
    """Render pricing anomalies tab"""
    st.subheader("Pricing Anomalies")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Negative Margin Products**")
        st.markdown(f"<h2 style='color:{Theme.ACCENT_RED};margin:0;'>{len(negative)}</h2>", 
                   unsafe_allow_html=True)
    with col2:
        st.markdown("**Low Margin Products (<10%)**")
        st.markdown(f"<h2 style='color:{Theme.ACCENT_ORANGE};margin:0;'>{len(low)}</h2>", 
                   unsafe_allow_html=True)
    
    # Pricing anomaly explanation
    negative_loss = anomalies['negative_loss']
    create_explanation_box(
        "Pricing Anomaly Analysis",
        f"""<b>Critical Issue:</b> {len(negative)} products are priced below cost! 
        This represents direct losses of ${negative_loss:,.2f}.<br><br>
        <b>Possible Causes:</b><br>
        • Data entry errors<br>
        • Outdated pricing from supplier cost increases<br>
        • Promotional pricing not flagged correctly<br>
        • Incorrect cost allocation<br><br>
        <b>Immediate Action Required:</b> Review and correct these pricing errors within 24-48 hours.""",
        "🚨"
    )
    
    # Negative margin products table
    if len(negative) > 0:
        with st.expander(f"🔴 View {len(negative)} Negative Margin Products", expanded=True):
            display_neg = negative[['product_id', 'sku', 'product_name', 'category', 
                                    'unit_cost', 'unit_price', 'calc_margin', 'stock_level']].copy()
            display_neg['loss_per_unit'] = display_neg['unit_cost'] - display_neg['unit_price']
            display_neg['total_exposure'] = display_neg['loss_per_unit'] * display_neg['stock_level']
            display_neg = display_neg.sort_values('total_exposure', ascending=False)
            display_neg.columns = ['ID', 'SKU', 'Product Name', 'Category', 'Unit Cost', 
                                  'Unit Price', 'Margin %', 'Stock', 'Loss/Unit', 'Total Exposure']
            st.dataframe(display_neg, use_container_width=True, hide_index=True)
            
            total_exposure = (negative['unit_cost'] - negative['unit_price']).clip(lower=0).mul(
                negative['stock_level']).sum()
            st.error(f"⚠️ Total Exposure at Current Stock Levels: ${total_exposure:,.2f}")
    
    # Low margin products table
    if len(low) > 0:
        with st.expander(f"🟠 View {len(low)} Low Margin Products (less than 10%)", expanded=False):
            display_low = low[['product_id', 'sku', 'product_name', 'category', 
                              'unit_cost', 'unit_price', 'calc_margin']].copy()
            display_low = display_low.sort_values('calc_margin')
            display_low.columns = ['ID', 'SKU', 'Product Name', 'Category', 
                                  'Unit Cost', 'Unit Price', 'Margin %']
            st.dataframe(display_low, use_container_width=True, hide_index=True)
            st.warning(f"💡 Consider price increases or supplier renegotiation for these {len(low)} products")
    
    create_recommendation([
        {"title": "Fix Negative Margin Products Immediately",
         "desc": f"Review all {len(negative)} products. Correct pricing or discontinue if not fixable.",
         "impact": f"Prevent ${negative_loss:,.0f} in losses"}
    ], priority="critical")


def _render_invoice_anomalies(data: Dict, discrepant: pd.DataFrame, invoices: pd.DataFrame):
    """Render invoice anomalies tab"""
    st.subheader("Invoice Anomalies")
    
    total_discrepancy = discrepant['discrepancy'].sum() if len(discrepant) > 0 else 0
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Discrepant Invoices**")
        st.markdown(f"<h2 style='color:{Theme.ACCENT_BLUE};margin:0;'>{len(discrepant)}</h2>", 
                   unsafe_allow_html=True)
    with col2:
        st.markdown("**Total Discrepancy Amount**")
        st.markdown(f"<h2 style='color:{Theme.ACCENT_ORANGE};margin:0;'>${abs(total_discrepancy):,.2f}</h2>", 
                   unsafe_allow_html=True)
    
    # Invoice anomaly explanation
    invoice_pct = len(discrepant) / len(invoices) * 100 if len(invoices) > 0 else 0
    labor_cost = len(discrepant) * 3 * 50
    
    create_explanation_box(
        "Invoice Discrepancy Impact",
        f"""<b>Detected:</b> {len(discrepant)} invoices ({invoice_pct:.1f}% of total) 
        with discrepancies totaling ${abs(total_discrepancy):,.2f}.<br><br>
        <b>Industry Benchmark:</b> Best-in-class operations maintain less than 2% invoice error rate.<br><br>
        <b>Cost Impact:</b> Est. {len(discrepant) * 3} hours or ${labor_cost:,} in labor costs to resolve.""",
        "⚠️"
    )
    
    if len(discrepant) > 0:
        discrepant = discrepant.merge(
            data['suppliers'][['supplier_id', 'supplier_name']], 
            on='supplier_id', 
            how='left'
        )
        overcharges = discrepant[discrepant['discrepancy'] > 10].copy()
        undercharges = discrepant[discrepant['discrepancy'] < -10].copy()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(
                "Overcharges (You Owe Less)", 
                len(overcharges), 
                delta=f"${overcharges['discrepancy'].sum():,.2f}" if len(overcharges) > 0 else "$0"
            )
        with col2:
            st.metric(
                "Undercharges (You Owe More)", 
                len(undercharges), 
                delta=f"${abs(undercharges['discrepancy'].sum()):,.2f}" if len(undercharges) > 0 else "$0"
            )
        
        # Overcharges table
        with st.expander(f"🔴 View {len(overcharges)} Overcharged Invoices", expanded=True):
            if len(overcharges) > 0:
                display_over = overcharges[['invoice_id', 'supplier_name', 'po_amount', 
                                           'invoice_amount', 'discrepancy', 'invoice_date']].copy()
                display_over = display_over.sort_values('discrepancy', ascending=False)
                display_over.columns = ['Invoice ID', 'Supplier', 'PO Amount', 
                                       'Invoice Amount', 'Overcharge', 'Date']
                st.dataframe(display_over, use_container_width=True, hide_index=True)
                st.success(f"💰 Total Recovery Opportunity: ${overcharges['discrepancy'].sum():,.2f}")
            else:
                st.info("No overcharges detected")
        
        # Undercharges table
        with st.expander(f"🟠 View {len(undercharges)} Undercharged Invoices", expanded=False):
            if len(undercharges) > 0:
                display_under = undercharges[['invoice_id', 'supplier_name', 'po_amount', 
                                             'invoice_amount', 'discrepancy', 'invoice_date']].copy()
                display_under = display_under.sort_values('discrepancy')
                display_under['discrepancy'] = display_under['discrepancy'].abs()
                display_under.columns = ['Invoice ID', 'Supplier', 'PO Amount', 
                                        'Invoice Amount', 'Undercharge', 'Date']
                st.dataframe(display_under, use_container_width=True, hide_index=True)
            else:
                st.info("No undercharges detected")
        
        # By supplier summary
        with st.expander("📊 Discrepancy Summary by Supplier", expanded=False):
            by_supplier = discrepant.groupby('supplier_name').agg({
                'invoice_id': 'count',
                'discrepancy': ['sum', 'mean']
            }).reset_index()
            by_supplier.columns = ['Supplier', 'Invoice Count', 'Total Discrepancy', 'Avg Discrepancy']
            by_supplier = by_supplier.sort_values('Total Discrepancy', ascending=False)
            st.dataframe(by_supplier, use_container_width=True, hide_index=True)
    
    overcharge_sum = discrepant[discrepant['discrepancy'] > 10]['discrepancy'].sum() if len(discrepant) > 0 else 0
    overcharge_count = len(discrepant[discrepant['discrepancy'] > 10]) if len(discrepant) > 0 else 0
    
    create_recommendation([
        {"title": "Recover Overcharges from Suppliers",
         "desc": f"Contact suppliers for {overcharge_count} overcharged invoices.",
         "impact": f"Recover ${overcharge_sum:,.2f}"},
        {"title": "Implement 3-Way Matching",
         "desc": "Deploy 3-way matching system (PO → Receipt → Invoice) to catch discrepancies before payment.",
         "impact": f"Reduce discrepancies from {invoice_pct:.1f}% to less than 2%"}
    ], priority="high")


def _render_delivery_anomalies(data: Dict, severely_delayed: pd.DataFrame):
    """Render delivery anomalies tab"""
    st.subheader("Delivery Anomalies")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Severely Delayed Orders (>7 days)**")
        st.markdown(f"<h2 style='color:{Theme.ACCENT_ORANGE};margin:0;'>{len(severely_delayed)}</h2>", 
                   unsafe_allow_html=True)
    with col2:
        if len(severely_delayed) > 0:
            avg_delay = severely_delayed['delay_days'].mean()
            st.markdown("**Average Delay**")
            st.markdown(f"<h2 style='color:{Theme.ACCENT_RED};margin:0;'>{avg_delay:.1f} days</h2>", 
                       unsafe_allow_html=True)
    
    if len(severely_delayed) > 0:
        severely_delayed = severely_delayed.merge(
            data['suppliers'][['supplier_id', 'supplier_name']], 
            on='supplier_id', 
            how='left'
        )
        
        st.markdown("**Top Offenders by Supplier:**")
        top_offenders = severely_delayed.groupby(['supplier_id', 'supplier_name']).agg({
            'shipment_id': 'count',
            'delay_days': ['mean', 'max']
        }).reset_index()
        top_offenders.columns = ['Supplier ID', 'Supplier Name', 'Delayed Shipments', 
                                 'Avg Days Late', 'Max Days Late']
        top_offenders = top_offenders.sort_values('Delayed Shipments', ascending=False)
        st.dataframe(top_offenders.head(10), use_container_width=True, hide_index=True)
        
        # All delayed shipments
        with st.expander(f"📦 View All {len(severely_delayed)} Delayed Shipments", expanded=False):
            display_delayed = severely_delayed[['shipment_id', 'supplier_name', 'po_id', 
                                               'expected_date', 'actual_date', 'delay_days', 
                                               'qty_expected', 'qty_received']].copy()
            display_delayed = display_delayed.sort_values('delay_days', ascending=False)
            display_delayed.columns = ['Shipment ID', 'Supplier', 'PO ID', 'Expected Date', 
                                       'Actual Date', 'Days Late', 'Qty Expected', 'Qty Received']
            st.dataframe(display_delayed, use_container_width=True, hide_index=True)
        
        # Delay distribution analysis
        with st.expander("📊 Delay Distribution Analysis", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                fig = px.histogram(
                    severely_delayed, x='delay_days', nbins=20,
                    title='Distribution of Delay Days',
                    labels={'delay_days': 'Days Late', 'count': 'Number of Shipments'}
                )
                fig.update_layout(**get_plotly_layout())
                st.plotly_chart(fig, use_container_width=True)
            with col2:
                top_10 = top_offenders.head(10)
                fig = px.bar(
                    top_10, x='Supplier Name', y='Delayed Shipments',
                    title='Delayed Shipments by Supplier (Top 10)',
                    color='Avg Days Late', 
                    color_continuous_scale=['#D97706', '#ef4444']
                )
                fig.update_layout(**get_plotly_layout())
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
        
        # Delay impact explanation
        create_explanation_box(
            "Delivery Delay Impact",
            f"""<b>Operational Impact:</b><br>
            • {len(severely_delayed)} severely delayed shipments (>7 days late)<br>
            • Average delay: {severely_delayed['delay_days'].mean():.1f} days<br>
            • Maximum delay: {severely_delayed['delay_days'].max():.0f} days<br><br>
            <b>Business Consequences:</b><br>
            • Stockouts and lost sales<br>
            • Emergency expedited shipping costs<br>
            • Customer dissatisfaction<br>
            • Disrupted promotional plans<br><br>
            <b>Root Cause Categories:</b><br>
            • Supplier production issues<br>
            • Transportation/logistics problems<br>
            • Customs/regulatory delays<br>
            • Capacity constraints""",
            "🚚"
        )
    else:
        st.success("✅ No severely delayed shipments detected!")
    
    create_recommendation([
        {"title": "Address Chronic Late Suppliers",
         "desc": "Review SLAs with suppliers showing repeated delays. Consider penalties or alternative sourcing.",
         "impact": "Reduce stockouts by 20-30%"},
        {"title": "Implement Supplier Scorecards",
         "desc": "Track on-time delivery as a key supplier performance metric with quarterly reviews.",
         "impact": "Improve on-time delivery from current levels to 95%+"},
        {"title": "Diversify Supply Base",
         "desc": "For critical SKUs, qualify secondary suppliers to reduce single-source risk.",
         "impact": "Reduce supply disruption risk by 50%"}
    ], priority="high")

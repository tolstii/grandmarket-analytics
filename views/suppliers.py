"""
GrandMarket Analytics Platform - Suppliers Page
Supplier performance matrix, cost savings, invoice reconciliation.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import Dict

from analytics import get_supplier_scores, supplier_cost_savings, invoice_reconciliation
from components import (
    create_page_header, create_explanation_box, create_recommendation,
    create_supplier_card, get_plotly_layout, format_currency, format_number_short
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the supplier management page"""
    create_page_header(
        "Supplier Performance & Reliability",
        "Vendor scoring, cost savings opportunities, and invoice reconciliation",
        "🏭"
    )
    
    tab1, tab2, tab3 = st.tabs([
        "📊 Performance Matrix",
        "💰 Cost Savings",
        "📋 Invoice Reconciliation"
    ])
    
    with tab1:
        _render_performance_tab(data)
    
    with tab2:
        _render_savings_tab(data)
    
    with tab3:
        _render_reconciliation_tab(data)


def _render_performance_tab(data: Dict[str, pd.DataFrame]):
    """Render supplier performance tab"""
    st.subheader("Supplier Reliability Scores")
    scores = get_supplier_scores(data)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ⭐ Top 5 Suppliers")
        top_suppliers = scores.nlargest(5, 'reliability_score')
        for _, row in top_suppliers.iterrows():
            st.markdown(create_supplier_card(
                row['supplier_name'],
                row['reliability_score'],
                {'on_time': row['on_time_pct'], 'fill_rate': row['fill_rate']},
                is_top=True
            ), unsafe_allow_html=True)
    
    with col2:
        st.markdown("### ⚠️ Bottom 5 Suppliers")
        bottom_suppliers = scores.nsmallest(5, 'reliability_score')
        for _, row in bottom_suppliers.iterrows():
            st.markdown(create_supplier_card(
                row['supplier_name'],
                row['reliability_score'],
                {'on_time': row['on_time_pct'], 'fill_rate': row['fill_rate']},
                is_top=False
            ), unsafe_allow_html=True)
    
    create_explanation_box(
        "Supplier Reliability Score Methodology",
        """<b>How We Calculate (0-100 scale):</b><br>
        • <b>40%</b> - On-Time Delivery Rate<br>
        • <b>25%</b> - Fill Rate (quantity delivered vs ordered)<br>
        • <b>20%</b> - Average Delay Penalty Score<br>
        • <b>15%</b> - Consistency Score (delivery time variability)<br><br>
        <b>Score Interpretation:</b><br>
        • <b>90-100:</b> Excellent - Preferred supplier status<br>
        • <b>75-89:</b> Good - Reliable partner<br>
        • <b>60-74:</b> Acceptable - Monitor closely<br>
        • <b>Below 60:</b> Poor - Seek alternatives""",
        "📊"
    )
    
    # Scatter plot
    st.subheader("Supplier Performance Matrix")
    fig = px.scatter(
        scores, x='on_time_pct', y='fill_rate', size='total_shipments',
        color='reliability_score', hover_data=['supplier_name'],
        labels={'on_time_pct': 'On-Time Delivery %', 'fill_rate': 'Fill Rate %'},
        color_continuous_scale=['#ef4444', '#D97706', '#059669']
    )
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)


def _render_savings_tab(data: Dict[str, pd.DataFrame]):
    """Render cost savings tab"""
    st.subheader("Supplier Cost Savings Opportunities")
    savings = supplier_cost_savings(data)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Delay Penalties", f"${savings['delay_penalties'].sum():,.0f}")
    with col2:
        st.metric("Overcharge Recovery", f"${savings['overcharge_recovery'].sum():,.0f}")
    with col3:
        st.metric("Total Opportunity", f"${savings['total_savings_opportunity'].sum():,.0f}")
    
    create_explanation_box(
        "Cost Savings Calculation",
        f"""<b>Delay Penalties:</b> Average Delay Days × Number of Shipments × Penalty per Day<br><br>
        <b>Overcharge Recovery:</b> Sum of invoice amounts exceeding PO amounts<br><br>
        <b>Leverage Score:</b> Combines performance gaps for negotiating power (0-100)<br><br>
        <b>Total Opportunity:</b> {format_number_short(savings['total_savings_opportunity'].sum())}""",
        "💰"
    )
    
    st.dataframe(
        savings[savings['total_savings_opportunity'] > 0][
            ['supplier_name', 'delay_penalties', 'overcharge_recovery', 
             'total_savings_opportunity', 'leverage_score']
        ].head(20),
        use_container_width=True,
        hide_index=True
    )


def _render_reconciliation_tab(data: Dict[str, pd.DataFrame]):
    """Render invoice reconciliation tab"""
    st.subheader("Invoice Reconciliation")
    recon = invoice_reconciliation(data)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Discrepancy Count", recon['discrepancy_count'])
    with col2:
        st.metric("Total Discrepancy", f"${recon['total_discrepancy']:,.0f}")
    with col3:
        st.metric("Overcharges", f"${recon['overcharges']:,.0f}")
    with col4:
        st.metric("Undercharges", f"${abs(recon['undercharges']):,.0f}")
    
    create_explanation_box(
        "Invoice Discrepancy Analysis",
        f"""<b>Detected:</b> {recon['discrepancy_count']} invoices with discrepancies<br><br>
        <b>Industry Benchmark:</b> Best-in-class < 2% error rate<br><br>
        <b>Causes:</b> Billing errors, price changes, quantity discrepancies""",
        "📋"
    )
    
    st.markdown("**Discrepancies by Supplier**")
    st.dataframe(
        recon['by_supplier'][recon['by_supplier']['total_discrepancy'].abs() > 0][
            ['supplier_name', 'invoice_count', 'total_discrepancy', 'discrepancy_rate']
        ].head(15),
        use_container_width=True,
        hide_index=True
    )

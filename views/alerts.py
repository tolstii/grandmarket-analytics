"""
GrandMarket Analytics Platform - Alerts Page
Alert monitoring, configuration, and drilldown analysis.
"""

import streamlit as st
import pandas as pd
from typing import Dict
from datetime import timedelta

from analytics import AlertSystem, get_inventory_risk, get_supplier_scores, get_dq_scores
from components import (
    create_page_header, create_explanation_box, create_alert_badge
)


def render(data: Dict[str, pd.DataFrame]):
    """Render the alerts monitoring page"""
    create_page_header(
        "Alert Center",
        "Real-time monitoring and threshold-based alerts",
        "🚨"
    )
    
    alert_system = AlertSystem(data)
    alerts = alert_system.check_all_alerts()
    
    # Summary
    col1, col2, col3, col4 = st.columns(4)
    
    critical = len([a for a in alerts if a.severity == 'Critical'])
    high = len([a for a in alerts if a.severity == 'High'])
    medium = len([a for a in alerts if a.severity == 'Medium'])
    
    with col1:
        st.metric("Total Alerts", len(alerts))
    with col2:
        st.metric("Critical", critical, delta="🔴" if critical > 0 else None)
    with col3:
        st.metric("High", high, delta="🟠" if high > 0 else None)
    with col4:
        st.metric("Medium", medium, delta="🔵" if medium > 0 else None)
    
    tab1, tab2 = st.tabs(["🚨 Active Alerts", "⚙️ Configuration"])
    
    with tab1:
        _render_active_alerts_tab(alerts, data)
    
    with tab2:
        _render_config_tab(data)


def _render_active_alerts_tab(alerts, data: Dict[str, pd.DataFrame]):
    """Render active alerts with drilldown"""
    st.subheader("Active Alerts")
    
    if alerts:
        # Sort by severity
        severity_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
        sorted_alerts = sorted(alerts, key=lambda x: severity_order.get(x.severity, 4))
        
        for alert in sorted_alerts:
            st.markdown(
                create_alert_badge(alert.severity, alert.message),
                unsafe_allow_html=True
            )
            
            # Drilldown expander
            with st.expander(f"📊 View Details: {alert.alert_name}"):
                _render_alert_drilldown(alert, data)
    else:
        st.success("✅ No active alerts - all systems operating normally")


def _render_alert_drilldown(alert, data: Dict[str, pd.DataFrame]):
    """Render drilldown details for a specific alert"""
    inventory_risk = get_inventory_risk(data)
    
    if alert.alert_name == 'Stockout Risk':
        st.markdown("**Products at Critical Stockout Risk**")
        critical = inventory_risk[inventory_risk['risk_tier'] == 'Critical']
        if len(critical) > 0:
            display_df = critical[['sku', 'product_name', 'on_hand_qty', 
                                   'days_to_stockout', 'daily_demand']].copy()
            display_df = display_df.sort_values('days_to_stockout')
            display_df.columns = ['SKU', 'Product', 'On Hand', 'Days to Stockout', 'Daily Demand']
            st.dataframe(display_df.head(20), use_container_width=True, hide_index=True)
            st.info("💡 **Action:** Expedite orders for these items or find alternative suppliers.")
    
    elif alert.alert_name == 'Supplier SLA Breach':
        st.markdown("**Suppliers Breaching SLA**")
        scores = get_supplier_scores(data)
        breached = scores[scores['sla_breach'] == True]
        if len(breached) > 0:
            display_df = breached[['supplier_name', 'on_time_pct', 'target_on_time_pct', 
                                   'fill_rate', 'reliability_score']].copy()
            display_df.columns = ['Supplier', 'On-Time %', 'Target %', 'Fill Rate', 'Score']
            st.dataframe(display_df.head(20), use_container_width=True, hide_index=True)
            st.info("💡 **Action:** Schedule performance review meetings with these suppliers.")
    
    elif alert.alert_name == 'Delivery Delay':
        st.markdown("**Delayed Shipments**")
        shipments = data['shipments']
        delayed = shipments[shipments['delay_days'] > 7].copy()
        if len(delayed) > 0:
            delayed = delayed.merge(
                data['suppliers'][['supplier_id', 'supplier_name']], 
                on='supplier_id', how='left'
            )
            by_supplier = delayed.groupby('supplier_name').agg({
                'shipment_id': 'count',
                'delay_days': 'mean'
            }).reset_index()
            by_supplier.columns = ['Supplier', 'Delayed Shipments', 'Avg Days Late']
            by_supplier = by_supplier.sort_values('Delayed Shipments', ascending=False)
            st.dataframe(by_supplier.head(20), use_container_width=True, hide_index=True)
            st.info("💡 **Action:** Review SLAs with repeat offenders and consider penalties.")
    
    elif alert.alert_name == 'High Value at Risk':
        st.markdown("**High-Value Inventory at Critical Risk**")
        critical = inventory_risk[inventory_risk['risk_tier'] == 'Critical'].copy()
        if len(critical) > 0:
            critical['value_at_risk'] = critical['on_hand_qty'] * critical['unit_cost']
            display_df = critical[['sku', 'product_name', 'on_hand_qty', 
                                   'days_to_stockout', 'value_at_risk']].copy()
            display_df = display_df.sort_values('value_at_risk', ascending=False)
            display_df.columns = ['SKU', 'Product', 'Qty', 'Days to Stockout', 'Value at Risk']
            st.dataframe(display_df.head(30), use_container_width=True, hide_index=True)
            total_risk = critical['value_at_risk'].sum()
            st.info(f"💡 **Action:** ${total_risk:,.0f} in inventory at risk. Prioritize reorders.")
    
    elif alert.alert_name == 'Revenue Drop':
        st.markdown("**Revenue Trend Analysis**")
        sales = data['sales']
        daily = sales.groupby('date')['revenue'].sum().reset_index()
        daily = daily.sort_values('date', ascending=False).head(60)
        st.line_chart(daily.set_index('date')['revenue'])
        st.info("💡 **Action:** Investigate causes - seasonality, competition, inventory issues.")
    
    elif alert.alert_name == 'Margin Below Target':
        st.markdown("**Margin Analysis by Category**")
        sales = data['sales'].copy()
        sales = sales.merge(data['products'][['product_id', 'category']], on='product_id', how='left')
        margin_by_cat = sales.groupby('category').agg({
            'revenue': 'sum',
            'gross_profit': 'sum'
        }).reset_index()
        margin_by_cat['margin_pct'] = (margin_by_cat['gross_profit'] / margin_by_cat['revenue'] * 100).round(1)
        margin_by_cat = margin_by_cat.sort_values('margin_pct')
        margin_by_cat.columns = ['Category', 'Revenue', 'Gross Profit', 'Margin %']
        st.dataframe(margin_by_cat, use_container_width=True, hide_index=True)
        st.info("💡 **Action:** Focus on lowest-margin categories. Review pricing and costs.")
    
    elif alert.alert_name == 'DQ Score Low':
        st.markdown("**Data Quality Scores by Table**")
        dq = get_dq_scores(data)
        st.dataframe(
            dq[['table', 'row_count', 'completeness', 'validity', 'consistency', 'overall_score']], 
            use_container_width=True, hide_index=True
        )
        st.info("💡 **Action:** Focus on tables with lowest scores. Implement validation rules.")
    
    else:
        st.write(f"Alert details: {alert.message}")
        st.write(f"Actual value: {alert.actual_value}, Threshold: {alert.threshold}")


def _render_config_tab(data: Dict[str, pd.DataFrame]):
    """Render alert configuration tab"""
    st.subheader("Alert Rule Configuration")
    
    config = data['alert_config'].copy()
    st.dataframe(
        config[['alert_name', 'metric', 'operator', 'threshold_value', 
                'severity', 'channel', 'enabled']],
        use_container_width=True,
        hide_index=True
    )
    
    create_explanation_box(
        "Alert System Overview",
        """<b>10 Configurable Alert Rules:</b><br>
        1. Revenue Drop (>15% decline) - Critical<br>
        2. Margin Below Target (<20%) - High<br>
        3. Stockout Risk (<7 days) - Critical<br>
        4. Supplier SLA Breach (<85%) - High<br>
        5. Invoice Discrepancy (>$500) - Medium<br>
        6. Dead Stock (>90 days) - Medium<br>
        7. Price Anomaly (>10%) - High<br>
        8. Delivery Delay (>7 days) - Medium<br>
        9. DQ Score Low (<90%) - High<br>
        10. High Value at Risk (>$50K) - Critical<br><br>
        <b>Channels:</b> Email, Slack, SMS (configurable per alert)<br><br>
        <b>Click on any active alert above to see detailed drilldown data.</b>""",
        "⚙️"
    )

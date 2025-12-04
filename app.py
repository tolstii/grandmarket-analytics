"""
GrandMarket International Analytics Platform v5.0
A comprehensive analytics POC for multi-store regional wholesale/retail chain.

This is the main entry point for the Streamlit application.

Author: GrandMarket Analytics Team
Version: 5.0 Enhanced
"""

import streamlit as st
import warnings
warnings.filterwarnings('ignore')

from config import Theme, COMPANY
from data import generate_comprehensive_data
from analytics import get_kpis, AlertSystem
from components import apply_dark_theme
from views import (
    dashboard, inventory, suppliers, promotions,
    cash_flow, alerts, sales_forecasting, executive_forecasts,
    anomaly_detection
)


# Page configuration
PAGES = {
    "📊 Dashboard": dashboard,
    "🎯 Executive Forecasts": executive_forecasts,
    "📈 Sales & Forecasting": sales_forecasting,
    "📦 Inventory": inventory,
    "🏭 Suppliers": suppliers,
    "🎯 Promotions": promotions,
    "💰 Cash Flow": cash_flow,
    "⚠️ Anomaly Detection": anomaly_detection,
    "🚨 Alerts": alerts
}


@st.cache_data(ttl=3600)
def load_data():
    """Load and cache the data"""
    return generate_comprehensive_data()


def render_sidebar(data):
    """Render the sidebar navigation and info"""
    st.sidebar.markdown("# 📊 GrandMarket")
    st.sidebar.markdown(
        f'<p style="color: #888; font-size: 0.85rem; margin-top: -10px;">'
        f'Analytics Platform v{COMPANY["version"]}</p>',
        unsafe_allow_html=True
    )
    
    st.sidebar.markdown("---")
    
    # Navigation section
    st.sidebar.markdown(
        '<p class="sidebar-section">📍 Navigation</p>',
        unsafe_allow_html=True
    )
    
    selected_page = st.sidebar.radio(
        "", 
        list(PAGES.keys()), 
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("---")
    
    # Data Summary section
    st.sidebar.markdown(
        '<p class="sidebar-section">📁 Data Summary</p>',
        unsafe_allow_html=True
    )
    st.sidebar.markdown(f"""
    <div class="sidebar-data-box">
        <p>📊 <strong>{len(data['sales']):,}</strong> Sales Records</p>
        <p>📦 <strong>{len(data['products']):,}</strong> Products</p>
        <p>🏭 <strong>{len(data['suppliers']):,}</strong> Suppliers</p>
        <p>🏪 <strong>{len(data['stores']):,}</strong> Stores</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick Stats
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p class="sidebar-section">⚡ Quick Stats</p>',
        unsafe_allow_html=True
    )
    
    # Get quick KPIs
    kpis = get_kpis(data)
    alert_system = AlertSystem(data)
    all_alerts = alert_system.check_all_alerts()
    critical_alerts = len([a for a in all_alerts if a.severity == 'Critical'])
    
    revenue_val = kpis['revenue']['value']
    margin_val = kpis['margin_pct']['value']
    
    st.sidebar.markdown(f"""
    <div class="sidebar-data-box">
        <p>💰 Revenue (30d): <strong>${revenue_val:,.0f}</strong></p>
        <p>📈 Margin: <strong>{margin_val:.1f}%</strong></p>
        <p>🚨 Active Alerts: <strong style="color: {'#ef4444' if critical_alerts > 0 else '#059669'};">{len(all_alerts)}</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p style="color: #666; font-size: 0.75rem; text-align: center;">'
        '© 2025 Vladimir Volkov<br>Data Quality Engineering</p>',
        unsafe_allow_html=True
    )
    
    return selected_page


def main():
    """Main application entry point"""
    # Page configuration
    st.set_page_config(
        page_title=f"{COMPANY['name']} Analytics",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply dark theme
    apply_dark_theme()
    
    # Load data
    with st.spinner("Loading data..."):
        data = load_data()
    
    # Render sidebar and get selected page
    selected_page = render_sidebar(data)
    
    # Render selected page
    page_module = PAGES[selected_page]
    page_module.render(data)


if __name__ == "__main__":
    main()

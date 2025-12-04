"""
GrandMarket Analytics Platform - UI Components
Reusable UI components and styling utilities for Streamlit.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Any, List, Optional

from config.settings import Theme


def apply_dark_theme():
    """Apply dark theme CSS with modern sidebar tabs"""
    st.markdown("""
    <style>
    /* Main background */
    .stApp {
        background-color: #0f0f0f;
    }
    
    /* HIDE DEFAULT STREAMLIT PAGES NAVIGATION */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    
    /* Hide the default page list that appears above sidebar content */
    [data-testid="stSidebar"] > div:first-child > div:first-child > div:first-child {
        display: none;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1a1a1a;
        border-right: 1px solid #333;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }
    
    /* Sidebar navigation tabs styling - CONSISTENT SIZE */
    [data-testid="stSidebar"] .stRadio > div {
        display: flex;
        flex-direction: column;
        gap: 4px;
        width: 100%;
    }
    
    [data-testid="stSidebar"] .stRadio > div > label {
        background-color: #252525;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 2px 0;
        cursor: pointer;
        transition: all 0.2s ease;
        border-left: 3px solid transparent;
        font-size: 14px;
        width: 100% !important;
        box-sizing: border-box;
        display: block !important;
        min-height: 44px;
    }
    
    [data-testid="stSidebar"] .stRadio > div > label:hover {
        background-color: #333333;
        border-left-color: #1E40AF;
    }
    
    [data-testid="stSidebar"] .stRadio > div > label[data-checked="true"],
    [data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
        background-color: #1E40AF;
        border-left-color: #3B82F6;
        color: white;
    }
    
    /* Hide radio button circles */
    [data-testid="stSidebar"] .stRadio > div > label > div:first-child {
        display: none;
    }
    
    /* Sidebar title styling */
    [data-testid="stSidebar"] h1 {
        font-size: 1.5rem !important;
        color: #ffffff !important;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #1E40AF;
        margin-bottom: 1rem;
    }
    
    /* Sidebar section headers */
    .sidebar-section {
        color: #888888;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 1.5rem 0 0.5rem 0;
        padding-left: 4px;
    }
    
    /* Data summary box in sidebar */
    .sidebar-data-box {
        background-color: #252525;
        border-radius: 8px;
        padding: 12px;
        margin-top: 1rem;
        border: 1px solid #333;
    }
    
    .sidebar-data-box p {
        margin: 4px 0;
        font-size: 0.85rem;
        color: #aaaaaa;
    }
    
    .sidebar-data-box strong {
        color: #ffffff;
    }
    
    /* Cards/containers */
    .stMetric {
        background-color: #1a1a1a;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #333;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #ffffff !important;
    }
    
    /* Text */
    p, span, label {
        color: #aaaaaa;
    }
    
    /* Custom metric card */
    .metric-card {
        background-color: #1a1a1a;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #333;
        margin-bottom: 1rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #ffffff;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #aaaaaa;
        margin-bottom: 0.5rem;
    }
    
    .metric-change-positive {
        color: #059669;
        font-size: 0.85rem;
    }
    
    .metric-change-negative {
        color: #ef4444;
        font-size: 0.85rem;
    }
    
    /* Alert badges */
    .alert-critical {
        background-color: #ef4444;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .alert-high {
        background-color: #D97706;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .alert-medium {
        background-color: #1E40AF;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    /* DataFrames */
    .dataframe {
        background-color: #1a1a1a !important;
    }
    
    /* Main content Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent;
        border-radius: 0;
        padding: 0;
        gap: 8px;
        border-bottom: 2px solid #333;
        padding-bottom: 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #888888;
        background-color: #1a1a1a;
        border-radius: 10px 10px 0 0;
        padding: 12px 24px;
        border: 2px solid #333;
        border-bottom: none;
        margin-bottom: -2px;
        font-weight: 500;
        font-size: 14px;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff;
        background-color: #252525;
        border-color: #444;
    }
    
    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
        background-color: #1E40AF !important;
        border-color: #1E40AF !important;
        box-shadow: 0 -2px 10px rgba(30, 64, 175, 0.3);
    }
    
    /* Tab panel content area */
    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 1.5rem;
    }
    
    /* Tab highlight bar */
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }
    </style>
    """, unsafe_allow_html=True)


def format_currency(value: float) -> str:
    """Format value as currency"""
    if pd.isna(value):
        return "N/A"
    return f"${value:,.2f}"


def format_number_short(value: float) -> str:
    """Format large numbers with K/M suffix"""
    if pd.isna(value):
        return "N/A"
    if abs(value) >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif abs(value) >= 1_000:
        return f"${value/1_000:.1f}K"
    return f"${value:,.0f}"


def create_metric_card(label: str, value: str, change: float) -> str:
    """Create a styled metric card HTML"""
    change_class = "metric-change-positive" if change >= 0 else "metric-change-negative"
    change_symbol = "+" if change >= 0 else ""
    change_icon = "↑" if change >= 0 else "↓"
    
    return f'''
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="{change_class}">{change_icon} {change_symbol}{change:.1f}% vs prior period</div>
    </div>
    '''


def create_alert_badge(severity: str, message: str) -> str:
    """Create an alert badge HTML"""
    severity_class = f"alert-{severity.lower()}"
    return f'''
    <div style="margin: 8px 0; padding: 12px; background-color: #1a1a1a; border-radius: 8px; border-left: 4px solid {'#ef4444' if severity == 'Critical' else '#D97706' if severity == 'High' else '#1E40AF'};">
        <span class="{severity_class}">{severity}</span>
        <span style="color: #ffffff; margin-left: 10px;">{message}</span>
    </div>
    '''


def create_page_header(title: str, subtitle: str, icon: str = "📊"):
    """Create a styled page header"""
    st.markdown(f"""
    <div style="padding: 1rem 0 2rem 0;">
        <h1 style="margin: 0; font-size: 2rem;">{icon} {title}</h1>
        <p style="color: #888; margin-top: 0.5rem;">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def create_explanation_box(title: str, content: str, icon: str = "📊"):
    """Create an explanation box with business insights"""
    html = f'''
    <div style="background:linear-gradient(135deg,#1a2a3a 0%,#1a1a2e 100%);
                border-left:4px solid #1E40AF;padding:20px;border-radius:12px;
                margin:20px 0;box-shadow:0 4px 6px rgba(0,0,0,0.3);">
        <div style="font-size:18px;font-weight:600;color:#ffffff;margin-bottom:12px;">
            {icon} {title}
        </div>
        <div style="font-size:14px;line-height:1.8;color:#cccccc;">{content}</div>
    </div>
    '''
    st.markdown(html, unsafe_allow_html=True)


def create_recommendation(recommendations: List[Dict[str, str]], priority: str = "high"):
    """Create recommendation cards with action items and impact estimates"""
    colors = {
        "critical": "#ef4444",
        "high": "#D97706",
        "medium": "#1E40AF",
        "low": "#059669"
    }
    color = colors.get(priority.lower(), "#D97706")
    
    def escape_html(text):
        if text is None:
            return ""
        return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
    html_parts = []
    html_parts.append(f'<div style="background:linear-gradient(135deg,#1a1a1a 0%,#252525 100%);border:2px solid {color};padding:24px;border-radius:16px;margin:24px 0;box-shadow:0 8px 16px rgba(0,0,0,0.4);">')
    html_parts.append(f'<div style="font-size:20px;font-weight:700;color:#ffffff;margin-bottom:20px;display:flex;align-items:center;gap:10px;">')
    html_parts.append(f'<span style="background:{color};padding:4px 12px;border-radius:6px;font-size:12px;">{priority.upper()} PRIORITY</span>')
    html_parts.append('💡 Recommended Actions</div>')
    
    for i, rec in enumerate(recommendations, 1):
        title = escape_html(rec.get('title', ''))
        desc = escape_html(rec.get('desc', ''))
        
        html_parts.append(f'<div style="background-color:#1a1a1a;padding:16px;margin:12px 0;border-radius:10px;border-left:4px solid {color};">')
        html_parts.append(f'<div style="font-weight:600;color:#ffffff;margin-bottom:8px;font-size:15px;">{i}. {title}</div>')
        html_parts.append(f'<div style="font-size:13px;color:#aaaaaa;margin-bottom:8px;">{desc}</div>')
        
        if 'impact' in rec:
            impact = escape_html(rec['impact'])
            html_parts.append(f'<div style="margin-top:10px;color:#059669;font-weight:600;font-size:14px;">💰 Estimated Impact: {impact}</div>')
        
        html_parts.append('</div>')
    
    html_parts.append('</div>')
    
    html = ''.join(html_parts)
    st.markdown(html, unsafe_allow_html=True)


def create_supplier_card(name: str, score: float, metrics: dict, is_top: bool = True) -> str:
    """Create a styled supplier performance card"""
    color = "#059669" if is_top else "#ef4444"
    on_time = metrics.get('on_time', 0)
    fill_rate = metrics.get('fill_rate', 0)
    return f'''
    <div style="background:linear-gradient(135deg,#1a1a1a 0%,#252525 100%);
                border-radius:12px;padding:20px;margin:10px 0;
                border-left:4px solid {color};box-shadow:0 4px 6px rgba(0,0,0,0.3);">
        <h4 style="color:#ffffff;margin:0 0 12px 0;font-size:16px;">{name}</h4>
        <div style="font-size:32px;color:{color};font-weight:700;margin-bottom:8px;">
            {score:.0f}/100
        </div>
        <div style="color:#888888;font-size:13px;">
            On-Time: {on_time:.1f}% | Fill Rate: {fill_rate:.1f}%
        </div>
    </div>
    '''


def get_plotly_layout() -> Dict[str, Any]:
    """Get standard Plotly layout configuration for dark theme"""
    return {
        'paper_bgcolor': Theme.SURFACE,
        'plot_bgcolor': Theme.SURFACE,
        'font': {'color': Theme.TEXT_PRIMARY},
        'xaxis': {
            'gridcolor': Theme.BORDER,
            'zerolinecolor': Theme.BORDER
        },
        'yaxis': {
            'gridcolor': Theme.BORDER,
            'zerolinecolor': Theme.BORDER
        },
        'margin': {'l': 40, 'r': 40, 't': 40, 'b': 40}
    }

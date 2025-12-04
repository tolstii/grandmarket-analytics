"""
GrandMarket Analytics Platform - Configuration Settings
Contains theme colors, company info, and global constants.
"""

class Theme:
    """Dark theme color configuration"""
    BACKGROUND = "#0f0f0f"
    SURFACE = "#1a1a1a"
    BORDER = "#333333"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#aaaaaa"
    TEXT_MUTED = "#666666"
    ACCENT_BLUE = "#1E40AF"
    ACCENT_GREEN = "#059669"
    ACCENT_ORANGE = "#D97706"
    ACCENT_RED = "#ef4444"
    ACCENT_PURPLE = "#7C3AED"
    ACCENT_CYAN = "#06B6D4"


# Company info for branding
COMPANY = {
    'name': 'GrandMarket International',
    'tagline': 'Data-Driven Excellence in Wholesale Operations',
    'version': '5.0 Enhanced'
}

# Data generation parameters
DATA_CONFIG = {
    'num_stores': 12,
    'num_departments': 10,
    'num_suppliers': 50,
    'num_products': 500,
    'num_purchase_orders': 800,
    'num_promotions': 300,
    'sales_years': 3,
    'random_seed': 42
}

# Alert thresholds (defaults)
ALERT_THRESHOLDS = {
    'revenue_drop_pct': -15,
    'margin_target_pct': 20,
    'stockout_risk_days': 7,
    'supplier_sla_pct': 85,
    'invoice_discrepancy': 500,
    'dead_stock_days': 90,
    'price_anomaly_pct': 10,
    'delivery_delay_days': 7,
    'dq_score_min': 90,
    'value_at_risk': 50000
}

# Forecast configuration defaults
FORECAST_DEFAULTS = {
    'horizon_days': 30,
    'confidence_level': 0.80,
    'min_history_days': 14,
    'smoothing_alpha': 0.3,
    'use_promo_adjustment': True,
    'use_price_elasticity': True
}

# EOQ parameters
EOQ_PARAMS = {
    'ordering_cost': 50,  # $ per order
    'holding_rate': 0.25  # 25% of unit cost per year
}

# DQ Profile B weights
DQ_WEIGHTS = {
    'completeness': 0.30,
    'validity': 0.25,
    'consistency': 0.20,
    'uniqueness': 0.15,
    'timeliness': 0.10
}

# Supplier score weights
SUPPLIER_SCORE_WEIGHTS = {
    'on_time': 0.40,
    'fill_rate': 0.25,
    'delay_score': 0.20,
    'consistency': 0.15
}

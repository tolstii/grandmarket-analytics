# 📊 GrandMarket International Analytics Platform

A comprehensive analytics proof-of-concept for multi-store regional wholesale/retail operations. Built with Streamlit for modern, professional analytics dashboards.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Overview

GrandMarket Analytics Platform provides predictive analytics, operational monitoring, supplier management, and data quality governance through an interactive dashboard. The platform demonstrates enterprise-grade analytics capabilities for wholesale distribution operations.

### Key Features

- **Executive Dashboard** - Real-time KPIs, alerts, and revenue trends
- **Executive Forecasts** - Scenario P&L, working capital optimization, SSS growth, revenue at risk
- **Inventory Intelligence** - ABC/XYZ classification, EOQ-based reorder recommendations
- **Supplier Performance** - Reliability scoring, cost savings identification
- **Promotion Analysis** - ROI tracking, lift achievement monitoring
- **Cash Flow Forecasting** - 90-day projections with AR/AP timing
- **Demand Forecasting** - Multi-method forecasting with product segmentation
- **Anomaly Detection** - Pricing errors, invoice discrepancies, delivery delays
- **Alert System** - 10 configurable threshold-based alerts

## 📁 Project Structure

```
grandmarket_analytics/
├── app.py                      # Main entry point
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── config/                     # Configuration & settings
│   ├── __init__.py
│   ├── settings.py             # Theme, constants, parameters
│   └── enums.py                # Enumerations
│
├── data/                       # Data generation
│   ├── __init__.py
│   └── generator.py            # Synthetic data generator
│
├── analytics/                  # Analytics engine
│   ├── __init__.py
│   ├── core.py                 # KPIs, inventory risk, supplier scores
│   ├── advanced.py             # ABC/XYZ, dead stock, promotions
│   ├── forecasting.py          # Demand forecasting methods
│   ├── alerts.py               # Alert system
│   └── executive.py            # CEO/CFO strategic forecasts
│
├── components/                 # UI components
│   ├── __init__.py
│   └── ui.py                   # Reusable UI elements
│
└── views/                      # Dashboard pages (renamed from pages to avoid Streamlit auto-detection)
    ├── __init__.py
    ├── dashboard.py            # Executive dashboard
    ├── executive_forecasts.py  # CEO/CFO strategic analytics
    ├── inventory.py            # Inventory management
    ├── suppliers.py            # Supplier performance
    ├── promotions.py           # Promotion analysis
    ├── cash_flow.py            # Cash flow forecasting
    ├── sales_forecasting.py    # Demand forecasting
    ├── anomaly_detection.py    # Pricing, invoice, delivery anomalies
    └── alerts.py               # Alert center
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/grandmarket-analytics.git
   cd grandmarket-analytics
   ```

2. **Create virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open browser**
   Navigate to `http://localhost:8501`

## 📊 Data Model

The platform generates synthetic data that mirrors real wholesale/distribution operations:

| Entity | Records | Description |
|--------|---------|-------------|
| Stores | 12 | Multi-region locations (NYC, NJ, NY, CT, PA) |
| Products | 500 | SKUs with pricing, elasticity, shelf life |
| Sales | ~300K | 3 years of transaction data |
| Suppliers | 50 | Vendor information and SLA targets |
| Inventory | ~3,600 | Current stock levels |
| Shipments | 800 | Delivery tracking with delays |
| Promotions | 300 | Campaign performance data |

### Seasonality Patterns

Sales data incorporates realistic business patterns:
- **Weekend uplift**: 30% increase on Saturday/Sunday
- **Monthly seasonality**: Sinusoidal pattern with 15% amplitude
- **Holiday effects**: 40% uplift during Thanksgiving and Christmas

## 🔧 Analytics Functions

### Core Analytics
- `get_kpis()` - Revenue, margin, units, transactions (30-day with period comparison)
- `get_inventory_risk()` - Days to stockout with risk classification
- `get_supplier_scores()` - Reliability score (0-100) with weighted formula
- `get_dq_scores()` - Data quality across 5 dimensions (Profile B weights)

### Advanced Analytics
- `abc_xyz_analysis()` - Pareto + variability classification (9-cell matrix)
- `get_reorder_recommendations()` - EOQ-based optimal order quantities
- `dead_stock_analysis()` - Markdown strategy recommendations
- `invoice_reconciliation()` - PO vs Invoice matching
- `supplier_cost_savings()` - Penalty and overcharge recovery
- `promotion_roi_analysis()` - Lift achievement and ROI tracking
- `cash_flow_forecast()` - 90-day projection with AR/AP timing

### Forecasting Methods
- **Moving Average** - Stable, low-volatility products
- **Exponential Smoothing** - Trend-sensitive forecasting
- **Holt-Winters** - Seasonal pattern capture
- **Ensemble** - Combined methods for high-volume items

### Executive Analytics (CEO/CFO)
- `scenario_pnl_forecast()` - 4-scenario P&L forecasting (Base/Upside/Downside/Stress)
- `working_capital_analysis()` - Cash Conversion Cycle optimization (DSO + DIO - DPO)
- `same_store_sales_growth()` - SSS growth by store and region with forecasting
- `revenue_at_risk_analysis()` - Quantified risk exposure by category

## 🚨 Alert System

10 configurable threshold-based rules:

| Alert | Threshold | Severity |
|-------|-----------|----------|
| Revenue Drop | >15% decline | Critical |
| Margin Below Target | <20% | High |
| Stockout Risk | <7 days | Critical |
| Supplier SLA Breach | <85% | High |
| Invoice Discrepancy | >$500 | Medium |
| Dead Stock | >90 days | Medium |
| Price Anomaly | >10% | High |
| Delivery Delay | >7 days | Medium |
| DQ Score Low | <90% | High |
| Value at Risk | >$50K | Critical |

## 🎨 Theme

Dark theme optimized for professional analytics:
- Background: `#0f0f0f`
- Surface: `#1a1a1a`
- Accent Blue: `#1E40AF`
- Accent Green: `#059669`
- Accent Orange: `#D97706`
- Accent Red: `#ef4444`

## 📈 Key Formulas

```python
# Margin calculation
margin_pct = (revenue - cogs) / revenue × 100

# Days to stockout
days_to_stockout = on_hand_qty / daily_demand

# Economic Order Quantity
EOQ = √(2 × annual_demand × 50 / (unit_cost × 0.25))

# Coefficient of Variation
CV = std(monthly_qty) / mean(monthly_qty)

# Supplier reliability score
score = on_time×0.40 + fill_rate×0.25 + delay_score×0.20 + consistency×0.15

# Cash Conversion Cycle
CCC = DSO + DIO - DPO

# Same-Store Sales Growth
SSS = (current_period_revenue - prior_period_revenue) / prior_period_revenue × 100

# Scenario Expected Value
expected_value = Σ (scenario_value × probability)
```

## 🛠️ Configuration

Key parameters can be adjusted in `config/settings.py`:

```python
# Data generation
DATA_CONFIG = {
    'num_stores': 12,
    'num_products': 500,
    'sales_years': 3,
    ...
}

# Alert thresholds
ALERT_THRESHOLDS = {
    'revenue_drop_pct': -15,
    'margin_target_pct': 20,
    'stockout_risk_days': 7,
    ...
}

# EOQ parameters
EOQ_PARAMS = {
    'ordering_cost': 50,
    'holding_rate': 0.25
}
```

## 🔮 Future Enhancements

- [ ] Database integration (PostgreSQL/ClickHouse)
- [ ] User authentication (OAuth/SAML)
- [ ] Real-time data streaming
- [ ] ML-based anomaly detection
- [ ] API endpoints for external integrations
- [ ] Automated report generation
- [ ] Mobile-responsive design

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👤 Author

**Vladimir Volkov**  
Data Quality Engineering & Analytics Consulting

---

*Built with ❤️ using Streamlit, Pandas, and Plotly*

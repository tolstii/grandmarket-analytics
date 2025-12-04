"""
GrandMarket Analytics Platform - Analytics Package
Contains all analytical functions and systems.
"""

from .core import (
    get_kpis,
    get_inventory_risk,
    get_supplier_scores,
    get_dq_scores,
    get_inventory_turnover,
    get_pricing_anomalies
)

from .advanced import (
    abc_xyz_analysis,
    get_reorder_recommendations,
    dead_stock_analysis,
    invoice_reconciliation,
    supplier_cost_savings,
    promotion_roi_analysis,
    cash_flow_forecast
)

from .forecasting import (
    forecast_demand_sku,
    forecast_demand_by_category,
    get_product_segmentation,
    get_forecast_accuracy_metrics,
    forecast_moving_average_method,
    forecast_exponential_smoothing_method,
    forecast_holt_winters_method,
    forecast_ensemble_method
)

from .alerts import Alert, AlertSystem

from .executive import (
    scenario_pnl_forecast,
    working_capital_analysis,
    same_store_sales_growth,
    revenue_at_risk_analysis,
    SCENARIOS,
    Scenario
)

__all__ = [
    # Core
    'get_kpis',
    'get_inventory_risk',
    'get_supplier_scores',
    'get_dq_scores',
    'get_inventory_turnover',
    'get_pricing_anomalies',
    # Advanced
    'abc_xyz_analysis',
    'get_reorder_recommendations',
    'dead_stock_analysis',
    'invoice_reconciliation',
    'supplier_cost_savings',
    'promotion_roi_analysis',
    'cash_flow_forecast',
    # Forecasting
    'forecast_demand_sku',
    'forecast_demand_by_category',
    'get_product_segmentation',
    'get_forecast_accuracy_metrics',
    'forecast_moving_average_method',
    'forecast_exponential_smoothing_method',
    'forecast_holt_winters_method',
    'forecast_ensemble_method',
    # Alerts
    'Alert',
    'AlertSystem',
    # Executive
    'scenario_pnl_forecast',
    'working_capital_analysis',
    'same_store_sales_growth',
    'revenue_at_risk_analysis',
    'SCENARIOS',
    'Scenario'
]

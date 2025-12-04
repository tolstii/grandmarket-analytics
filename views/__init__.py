"""
GrandMarket Analytics Platform - Views Package
Dashboard view/page modules.
"""

from . import dashboard
from . import inventory
from . import suppliers
from . import promotions
from . import cash_flow
from . import alerts
from . import sales_forecasting
from . import executive_forecasts
from . import anomaly_detection

__all__ = [
    'dashboard',
    'inventory',
    'suppliers',
    'promotions',
    'cash_flow',
    'alerts',
    'sales_forecasting',
    'executive_forecasts',
    'anomaly_detection'
]

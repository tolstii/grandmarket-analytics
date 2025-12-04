"""
GrandMarket Analytics Platform - Enumerations
Contains all enum classes used throughout the application.
"""

from enum import Enum


class Severity(Enum):
    """Alert severity levels"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class ForecastMethod(Enum):
    """Available forecasting methods"""
    MOVING_AVERAGE = "Moving Average"
    EXPONENTIAL_SMOOTHING = "Exponential Smoothing"
    HOLT_WINTERS = "Holt-Winters"
    ENSEMBLE = "Ensemble (ML-based)"


class ProductLifecycle(Enum):
    """Product lifecycle stages"""
    NEW = "New Launch"
    GROWTH = "Growth"
    MATURE = "Mature"
    DECLINE = "Decline"
    SEASONAL = "Seasonal"


class VelocityTier(Enum):
    """Product velocity classification"""
    FAST = "Fast Mover (A)"
    MEDIUM = "Medium Mover (B)"
    SLOW = "Slow Mover (C)"
    DEAD = "Dead Stock"


class RiskTier(Enum):
    """Inventory risk tiers based on days to stockout"""
    CRITICAL = "Critical"    # < 7 days
    HIGH = "High"           # 7-14 days
    MEDIUM = "Medium"       # 14-21 days
    LOW = "Low"             # > 21 days
    NO_DEMAND = "No Demand"


class ABCClass(Enum):
    """ABC inventory classification (by revenue contribution)"""
    A = "A"  # Top 80% of revenue
    B = "B"  # Next 15% of revenue
    C = "C"  # Bottom 5% of revenue


class XYZClass(Enum):
    """XYZ inventory classification (by demand variability)"""
    X = "X"  # CV < 0.5 (stable)
    Y = "Y"  # CV 0.5-1.0 (variable)
    Z = "Z"  # CV > 1.0 (unpredictable)


class DiscrepancyType(Enum):
    """Invoice discrepancy types"""
    NONE = "None"
    OVERCHARGE = "Overcharge"
    UNDERCHARGE = "Undercharge"


class PromoType(Enum):
    """Promotion types"""
    BOGO = "BOGO"
    PERCENT_OFF = "Percent Off"
    BUNDLE = "Bundle"
    CLEARANCE = "Clearance"
    SEASONAL = "Seasonal"
    FLASH_SALE = "Flash Sale"

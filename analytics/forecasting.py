"""
GrandMarket Analytics Platform - Forecasting Engine
Three-tier forecasting system with multiple methods.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from config.enums import VelocityTier, ProductLifecycle


def create_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Generate time-based features for forecasting models"""
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    
    # Basic time features
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_of_month'] = df['date'].dt.day
    df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)
    df['month'] = df['date'].dt.month
    df['quarter'] = df['date'].dt.quarter
    df['year'] = df['date'].dt.year
    
    # Binary flags
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
    df['is_month_start'] = df['day_of_month'].isin([1, 2, 3]).astype(int)
    df['is_month_end'] = df['day_of_month'].isin([28, 29, 30, 31]).astype(int)
    
    # Cyclical encoding for seasonality
    df['sin_day_of_week'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['cos_day_of_week'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
    df['sin_month'] = np.sin(2 * np.pi * df['month'] / 12)
    df['cos_month'] = np.cos(2 * np.pi * df['month'] / 12)
    
    return df


def get_holiday_multipliers(dates: pd.Series) -> pd.Series:
    """Get holiday/event multipliers for demand forecasting"""
    multipliers = pd.Series(1.0, index=dates.index)
    
    for idx, date in dates.items():
        month, day = date.month, date.day
        
        if month == 11 and 20 <= day <= 28:  # Thanksgiving
            multipliers[idx] = 1.45
        elif month == 12 and 15 <= day <= 31:  # Christmas
            multipliers[idx] = 1.40
        elif month == 1 and day <= 3:  # New Year
            multipliers[idx] = 1.20
        elif month == 2 and 1 <= day <= 10:  # Super Bowl
            multipliers[idx] = 1.25
        elif month == 4 and 10 <= day <= 20:  # Easter
            multipliers[idx] = 1.20
        elif month == 5 and 25 <= day <= 31:  # Memorial Day
            multipliers[idx] = 1.30
        elif month == 7 and 1 <= day <= 7:  # July 4th
            multipliers[idx] = 1.25
        elif month == 9 and 1 <= day <= 7:  # Labor Day
            multipliers[idx] = 1.20
        elif month == 8 and 15 <= day <= 31:  # Back to School
            multipliers[idx] = 1.15
    
    return multipliers


def forecast_moving_average_method(series: pd.Series, horizon: int, window: int = 7) -> Optional[Dict[str, Any]]:
    """
    Simple Moving Average forecast.
    Best for stable, low-volatility products.
    """
    if len(series) < window:
        return None
    
    ma = series.rolling(window=window).mean().iloc[-1]
    forecasts = [ma] * horizon
    std = series.tail(window * 2).std()
    ci_width = 1.645 * std
    
    return {
        'method': 'Moving Average',
        'forecast': forecasts,
        'lower': [max(0, f - ci_width) for f in forecasts],
        'upper': [f + ci_width for f in forecasts],
        'parameters': {'window': window}
    }


def forecast_exponential_smoothing_method(series: pd.Series, horizon: int, alpha: float = 0.3) -> Optional[Dict[str, Any]]:
    """
    Exponential Smoothing forecast.
    Best for products with recent trend importance.
    """
    if len(series) < 7:
        return None
    
    smoothed = series.ewm(alpha=alpha, adjust=False).mean()
    last_value = smoothed.iloc[-1]
    recent_trend = (smoothed.iloc[-1] - smoothed.iloc[-7]) / 7 if len(smoothed) >= 7 else 0
    
    forecasts = []
    for i in range(horizon):
        forecast = last_value + (recent_trend * (i + 1))
        forecasts.append(max(0, forecast))
    
    std = series.tail(14).std()
    lower, upper = [], []
    for i, f in enumerate(forecasts):
        ci_mult = 1 + (i * 0.02)
        ci_width = 1.645 * std * ci_mult
        lower.append(max(0, f - ci_width))
        upper.append(f + ci_width)
    
    return {
        'method': 'Exponential Smoothing',
        'forecast': forecasts,
        'lower': lower,
        'upper': upper,
        'parameters': {'alpha': alpha, 'trend': recent_trend}
    }


def forecast_holt_winters_method(
    series: pd.Series, 
    horizon: int,
    alpha: float = 0.3, 
    beta: float = 0.1, 
    gamma: float = 0.2,
    seasonal_period: int = 7
) -> Optional[Dict[str, Any]]:
    """
    Holt-Winters forecast with seasonality.
    Best for products with clear patterns.
    """
    if len(series) < seasonal_period * 2:
        return None
    
    n = len(series)
    
    # Initialize components
    level = series[:seasonal_period].mean()
    trend = (series[seasonal_period:2*seasonal_period].mean() - 
             series[:seasonal_period].mean()) / seasonal_period
    
    # Seasonality
    seasonals = []
    for i in range(seasonal_period):
        seasonal_avg = series[i::seasonal_period].mean()
        seasonals.append(seasonal_avg / level if level > 0 else 1.0)
    
    seasonal_sum = sum(seasonals)
    seasonals = [s * seasonal_period / seasonal_sum for s in seasonals]
    
    # Smooth through historical data
    levels = [level]
    trends = [trend]
    
    for t in range(1, n):
        season_idx = t % seasonal_period
        new_level = alpha * (series.iloc[t] / seasonals[season_idx]) + (1 - alpha) * (levels[-1] + trends[-1])
        new_trend = beta * (new_level - levels[-1]) + (1 - beta) * trends[-1]
        seasonals[season_idx] = gamma * (series.iloc[t] / new_level) + (1 - gamma) * seasonals[season_idx]
        levels.append(new_level)
        trends.append(new_trend)
    
    # Generate forecast
    forecasts = []
    for i in range(horizon):
        season_idx = (n + i) % seasonal_period
        forecast = (levels[-1] + trends[-1] * (i + 1)) * seasonals[season_idx]
        forecasts.append(max(0, forecast))
    
    std = series.tail(seasonal_period * 2).std()
    lower, upper = [], []
    for i, f in enumerate(forecasts):
        ci_mult = 1 + (i * 0.015)
        ci_width = 1.645 * std * ci_mult
        lower.append(max(0, f - ci_width))
        upper.append(f + ci_width)
    
    return {
        'method': 'Holt-Winters',
        'forecast': forecasts,
        'lower': lower,
        'upper': upper,
        'parameters': {'alpha': alpha, 'beta': beta, 'gamma': gamma},
        'seasonality': seasonals
    }


def forecast_ensemble_method(series: pd.Series, horizon: int) -> Optional[Dict[str, Any]]:
    """
    Ensemble forecast combining multiple methods.
    Best for high-volume products.
    """
    if len(series) < 14:
        return None
    
    # Get forecasts from each method
    ma = forecast_moving_average_method(series, horizon)
    es = forecast_exponential_smoothing_method(series, horizon)
    hw = forecast_holt_winters_method(series, horizon)
    
    methods_used = []
    weights = []
    method_forecasts = []
    
    if ma:
        methods_used.append('MA')
        weights.append(0.2)
        method_forecasts.append(ma['forecast'])
    if es:
        methods_used.append('ES')
        weights.append(0.3)
        method_forecasts.append(es['forecast'])
    if hw:
        methods_used.append('HW')
        weights.append(0.5)
        method_forecasts.append(hw['forecast'])
    
    if not method_forecasts:
        return None
    
    # Normalize weights
    total_weight = sum(weights)
    weights = [w / total_weight for w in weights]
    
    # Combine forecasts
    forecasts = []
    for i in range(horizon):
        weighted_sum = sum(mf[i] * w for mf, w in zip(method_forecasts, weights))
        forecasts.append(weighted_sum)
    
    # Confidence intervals
    std = series.tail(28).std()
    lower, upper = [], []
    for i, f in enumerate(forecasts):
        ci_mult = 1 + (i * 0.01)
        ci_width = 1.645 * std * ci_mult * 0.9  # Slightly tighter for ensemble
        lower.append(max(0, f - ci_width))
        upper.append(f + ci_width)
    
    return {
        'method': 'Ensemble',
        'forecast': forecasts,
        'lower': lower,
        'upper': upper,
        'methods_used': methods_used,
        'weights': weights
    }


def forecast_demand_sku(data: Dict[str, pd.DataFrame], horizon: int = 30) -> pd.DataFrame:
    """
    Tier 1: SKU-level demand forecast using Holt-Winters exponential smoothing.
    """
    sales = data['sales'].copy()
    products = data['products'].copy()
    
    # Aggregate daily sales by product
    daily_product_sales = sales.groupby(['date', 'product_id']).agg({
        'qty': 'sum',
        'revenue': 'sum',
        'promo_flag': 'max'
    }).reset_index()
    
    # Get recent sales for forecasting (last 90 days)
    max_date = daily_product_sales['date'].max()
    recent_cutoff = max_date - timedelta(days=90)
    recent_sales = daily_product_sales[daily_product_sales['date'] >= recent_cutoff]
    
    # Get top products by volume
    top_products = recent_sales.groupby('product_id')['qty'].sum().nlargest(50).index.tolist()
    
    forecasts = []
    
    for product_id in top_products:
        prod_sales = recent_sales[recent_sales['product_id'] == product_id].copy()
        prod_sales = prod_sales.sort_values('date')
        
        if len(prod_sales) < 14:
            continue
        
        # Use Holt-Winters for products with enough history
        series = prod_sales['qty']
        result = forecast_holt_winters_method(series, horizon)
        
        if result is None:
            result = forecast_exponential_smoothing_method(series, horizon)
        
        if result is None:
            continue
        
        # Get product info
        prod_info = products[products['product_id'] == product_id].iloc[0]
        
        # Generate forecast dates
        last_date = prod_sales['date'].max()
        future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=horizon, freq='D')
        
        for i, future_date in enumerate(future_dates):
            forecasts.append({
                'product_id': product_id,
                'sku': prod_info['sku'],
                'product_name': prod_info['product_name'],
                'category': prod_info.get('category', 'Unknown'),
                'forecast_date': future_date,
                'forecast_qty': round(result['forecast'][i], 0),
                'forecast_lower': round(result['lower'][i], 0),
                'forecast_upper': round(result['upper'][i], 0),
                'forecast_revenue': round(result['forecast'][i] * prod_info['unit_price'], 2),
                'method': result['method']
            })
    
    return pd.DataFrame(forecasts)


def forecast_demand_by_category(data: Dict[str, pd.DataFrame], horizon: int = 30) -> pd.DataFrame:
    """
    Tier 1: Category-level demand forecast with aggregation.
    """
    sales = data['sales'].copy()
    products = data['products'].copy()
    
    # Add category to sales
    sales = sales.merge(products[['product_id', 'category']], on='product_id', how='left')
    
    # Daily sales by category
    daily_cat = sales.groupby(['date', 'category']).agg({
        'qty': 'sum',
        'revenue': 'sum'
    }).reset_index()
    
    # Get last 90 days
    max_date = daily_cat['date'].max()
    recent_cutoff = max_date - timedelta(days=90)
    recent_sales = daily_cat[daily_cat['date'] >= recent_cutoff]
    
    categories = recent_sales['category'].unique()
    forecasts = []
    
    for category in categories:
        cat_sales = recent_sales[recent_sales['category'] == category].copy()
        cat_sales = cat_sales.sort_values('date')
        
        if len(cat_sales) < 14:
            continue
        
        # Exponential smoothing
        alpha = 0.3
        cat_sales['smoothed_qty'] = cat_sales['qty'].ewm(alpha=alpha, adjust=False).mean()
        cat_sales['smoothed_rev'] = cat_sales['revenue'].ewm(alpha=alpha, adjust=False).mean()
        
        # Weekly pattern
        cat_sales['day_of_week'] = pd.to_datetime(cat_sales['date']).dt.dayofweek
        weekly_pattern = cat_sales.groupby('day_of_week')['qty'].mean()
        weekly_pattern = weekly_pattern / weekly_pattern.mean()
        
        # Last values and trend
        last_qty = cat_sales['smoothed_qty'].iloc[-1]
        last_rev = cat_sales['smoothed_rev'].iloc[-1]
        last_date = cat_sales['date'].max()
        
        recent_avg = cat_sales['qty'].tail(7).mean()
        older_avg = cat_sales['qty'].tail(14).head(7).mean()
        trend = (recent_avg - older_avg) / 7 if older_avg > 0 else 0
        
        # Generate forecast
        future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=horizon, freq='D')
        
        for i, future_date in enumerate(future_dates):
            day_of_week = future_date.dayofweek
            weekly_mult = weekly_pattern.get(day_of_week, 1.0)
            
            # Holiday multiplier
            holiday_mult = 1.0
            month, day = future_date.month, future_date.day
            if month == 11 and 20 <= day <= 28:
                holiday_mult = 1.45
            elif month == 12 and 15 <= day <= 31:
                holiday_mult = 1.40
            
            forecast_qty = max(0, (last_qty + trend * (i + 1)) * weekly_mult * holiday_mult)
            forecast_rev = max(0, (last_rev + trend * (i + 1) * 
                                   (last_rev/last_qty if last_qty > 0 else 0)) * 
                              weekly_mult * holiday_mult)
            
            # Confidence intervals
            ci_width_qty = forecast_qty * 0.15 * (1 + i * 0.005)
            ci_width_rev = forecast_rev * 0.15 * (1 + i * 0.005)
            
            forecasts.append({
                'category': category,
                'forecast_date': future_date,
                'forecast_qty': round(forecast_qty, 0),
                'forecast_qty_lower': round(max(0, forecast_qty - ci_width_qty), 0),
                'forecast_qty_upper': round(forecast_qty + ci_width_qty, 0),
                'forecast_revenue': round(forecast_rev, 2),
                'forecast_revenue_lower': round(max(0, forecast_rev - ci_width_rev), 2),
                'forecast_revenue_upper': round(forecast_rev + ci_width_rev, 2),
                'day_of_week': day_of_week,
                'holiday_mult': holiday_mult
            })
    
    return pd.DataFrame(forecasts)


def get_product_segmentation(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Segment products by velocity, lifecycle, and demand volatility.
    Auto-select best forecasting method per segment.
    """
    sales = data['sales'].copy()
    products = data['products'].copy()
    
    # Calculate metrics
    max_date = sales['date'].max()
    recent_90 = sales[sales['date'] >= max_date - timedelta(days=90)]
    recent_30 = sales[sales['date'] >= max_date - timedelta(days=30)]
    prior_30 = sales[(sales['date'] >= max_date - timedelta(days=60)) & 
                     (sales['date'] < max_date - timedelta(days=30))]
    
    # Aggregate by product
    product_metrics = recent_90.groupby('product_id').agg({
        'qty': ['sum', 'mean', 'std'],
        'revenue': 'sum',
        'date': ['min', 'max', 'nunique']
    }).reset_index()
    product_metrics.columns = ['product_id', 'total_qty', 'avg_daily_qty', 'std_qty',
                               'total_revenue', 'first_sale', 'last_sale', 'active_days']
    
    # Recent vs prior for trend
    recent_by_prod = recent_30.groupby('product_id')['qty'].sum().reset_index()
    recent_by_prod.columns = ['product_id', 'recent_qty']
    
    prior_by_prod = prior_30.groupby('product_id')['qty'].sum().reset_index()
    prior_by_prod.columns = ['product_id', 'prior_qty']
    
    product_metrics = product_metrics.merge(recent_by_prod, on='product_id', how='left')
    product_metrics = product_metrics.merge(prior_by_prod, on='product_id', how='left')
    product_metrics['recent_qty'] = product_metrics['recent_qty'].fillna(0)
    product_metrics['prior_qty'] = product_metrics['prior_qty'].fillna(0)
    
    # Calculate CV and growth rate
    product_metrics['cv'] = np.where(
        product_metrics['avg_daily_qty'] > 0,
        product_metrics['std_qty'] / product_metrics['avg_daily_qty'],
        999
    )
    
    product_metrics['growth_rate'] = np.where(
        product_metrics['prior_qty'] > 0,
        (product_metrics['recent_qty'] - product_metrics['prior_qty']) / product_metrics['prior_qty'],
        0
    )
    
    # Velocity tier
    qty_percentiles = product_metrics['total_qty'].quantile([0.2, 0.5, 0.8])
    
    def assign_velocity(qty):
        if qty <= 0:
            return VelocityTier.DEAD.value
        elif qty >= qty_percentiles[0.8]:
            return VelocityTier.FAST.value
        elif qty >= qty_percentiles[0.5]:
            return VelocityTier.MEDIUM.value
        else:
            return VelocityTier.SLOW.value
    
    product_metrics['velocity_tier'] = product_metrics['total_qty'].apply(assign_velocity)
    
    # Lifecycle stage
    def assign_lifecycle(row):
        if row['active_days'] < 30:
            return ProductLifecycle.NEW.value
        elif row['growth_rate'] > 0.15:
            return ProductLifecycle.GROWTH.value
        elif row['growth_rate'] < -0.15:
            return ProductLifecycle.DECLINE.value
        elif row['cv'] > 1.5:
            return ProductLifecycle.SEASONAL.value
        else:
            return ProductLifecycle.MATURE.value
    
    product_metrics['lifecycle_stage'] = product_metrics.apply(assign_lifecycle, axis=1)
    
    # Demand volatility
    def assign_volatility(cv):
        if cv < 0.5:
            return "Low"
        elif cv < 1.0:
            return "Medium"
        else:
            return "High"
    
    product_metrics['demand_volatility'] = product_metrics['cv'].apply(assign_volatility)
    
    # Recommended method
    def recommend_method(row):
        lifecycle = row['lifecycle_stage']
        volatility = row['demand_volatility']
        velocity = row['velocity_tier']
        
        if lifecycle == ProductLifecycle.NEW.value:
            return "Qualitative + Similar Product"
        elif velocity == VelocityTier.DEAD.value:
            return "Minimal Forecast"
        elif volatility == "High" or lifecycle == ProductLifecycle.SEASONAL.value:
            return "Holt-Winters"
        elif velocity == VelocityTier.FAST.value:
            return "Ensemble"
        elif volatility == "Low":
            return "Moving Average"
        else:
            return "Exponential Smoothing"
    
    product_metrics['recommended_method'] = product_metrics.apply(recommend_method, axis=1)
    
    # Merge with product info
    product_metrics = product_metrics.merge(
        products[['product_id', 'sku', 'product_name', 'category', 'unit_price', 'shelf_life_days']],
        on='product_id', how='left'
    )
    
    return product_metrics


def get_forecast_accuracy_metrics(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """
    Calculate forecast accuracy metrics for model performance tracking.
    Uses historical data to compute backtesting metrics.
    """
    sales = data['sales'].copy()
    
    # Aggregate daily sales
    daily_sales = sales.groupby('date')['revenue'].sum().reset_index()
    daily_sales = daily_sales.sort_values('date')
    
    if len(daily_sales) < 60:
        return {'error': 'Insufficient data for accuracy calculation'}
    
    # Simple backtest: use last 30 days as "actual", forecast from prior 30
    actuals = daily_sales.tail(30)['revenue'].values
    
    # Simple forecast: 30-day average from prior period
    prior_avg = daily_sales.tail(60).head(30)['revenue'].mean()
    forecasts = np.full(30, prior_avg)
    
    # Calculate metrics
    errors = actuals - forecasts
    abs_errors = np.abs(errors)
    pct_errors = np.abs(errors / actuals) * 100
    
    mape = np.mean(pct_errors)
    mae = np.mean(abs_errors)
    rmse = np.sqrt(np.mean(errors ** 2))
    bias = np.mean(errors)
    
    # Hit rate (within 20%)
    within_20 = np.sum(pct_errors <= 20) / len(pct_errors) * 100
    
    return {
        'mape': round(mape, 2),
        'mae': round(mae, 2),
        'rmse': round(rmse, 2),
        'bias': round(bias, 2),
        'bias_pct': round(bias / np.mean(actuals) * 100, 2),
        'hit_rate_20pct': round(within_20, 1),
        'sample_size': len(actuals)
    }

"""
GrandMarket Analytics Platform - Core Analytics Functions
Contains fundamental analytics: KPIs, inventory risk, supplier scores, DQ scores.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any

from config.settings import DQ_WEIGHTS, SUPPLIER_SCORE_WEIGHTS


def get_kpis(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """
    Calculate key performance indicators for the last 30 days with period comparison.
    
    Returns:
        Dictionary with: revenue, gross_profit, margin_pct, units, transactions, avg_basket
        Each metric contains 'value' and 'change' (period-over-period %)
    """
    sales = data['sales']
    today = sales['date'].max()
    
    # Current period (last 30 days)
    current_start = today - timedelta(days=30)
    current_sales = sales[(sales['date'] > current_start) & (sales['date'] <= today)]
    
    # Previous period (30-60 days ago)
    prev_start = today - timedelta(days=60)
    prev_sales = sales[(sales['date'] > prev_start) & (sales['date'] <= current_start)]
    
    def calc_metrics(df):
        revenue = df['revenue'].sum()
        gross_profit = df['gross_profit'].sum()
        return {
            'revenue': revenue,
            'gross_profit': gross_profit,
            'margin_pct': (gross_profit / revenue * 100) if revenue > 0 else 0,
            'units': df['qty'].sum(),
            'transactions': len(df),
            'avg_basket': revenue / len(df) if len(df) > 0 else 0
        }
    
    current = calc_metrics(current_sales)
    previous = calc_metrics(prev_sales)
    
    # Calculate changes
    kpis = {}
    for key in current:
        change = ((current[key] - previous[key]) / previous[key] * 100) if previous[key] != 0 else 0
        kpis[key] = {
            'value': current[key],
            'change': change
        }
    
    return kpis


def get_inventory_risk(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Calculate days to stockout and risk tier for each product/store combination.
    
    Risk tiers:
        - Critical: < 7 days
        - High: 7-14 days
        - Medium: 14-21 days
        - Low: > 21 days
        - No Demand: No recent sales
    
    Returns:
        DataFrame with days_to_stockout and risk_tier columns
    """
    sales = data['sales']
    inventory = data['inventory']
    products = data['products']
    
    # Calculate daily demand (last 30 days)
    today = sales['date'].max()
    recent_sales = sales[sales['date'] > today - timedelta(days=30)]
    
    daily_demand = recent_sales.groupby(['store_id', 'product_id']).agg({
        'qty': 'sum'
    }).reset_index()
    daily_demand['daily_demand'] = daily_demand['qty'] / 30
    daily_demand = daily_demand[['store_id', 'product_id', 'daily_demand']]
    
    # Merge with inventory
    risk_df = inventory.merge(daily_demand, on=['store_id', 'product_id'], how='left')
    risk_df['daily_demand'] = risk_df['daily_demand'].fillna(0)
    
    # Calculate days to stockout
    risk_df['days_to_stockout'] = np.where(
        risk_df['daily_demand'] > 0,
        risk_df['on_hand_qty'] / risk_df['daily_demand'],
        999  # No demand = no stockout risk
    )
    
    # Assign risk tier
    def assign_risk(days):
        if days == 999:
            return 'No Demand'
        elif days < 7:
            return 'Critical'
        elif days < 14:
            return 'High'
        elif days < 21:
            return 'Medium'
        else:
            return 'Low'
    
    risk_df['risk_tier'] = risk_df['days_to_stockout'].apply(assign_risk)
    
    # Add product info (unit_cost already in inventory, so don't duplicate)
    risk_df = risk_df.merge(
        products[['product_id', 'sku', 'product_name', 'unit_price']], 
        on='product_id', 
        how='left'
    )
    
    return risk_df


def get_supplier_scores(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Calculate reliability score (0-100) for each supplier.
    
    Formula:
        on_time_pct × 0.40 + fill_rate × 0.25 + delay_score × 0.20 + consistency × 0.15
    
    Returns:
        DataFrame with supplier scores and metrics
    """
    shipments = data['shipments']
    suppliers = data['suppliers']
    vendor_sla = data['vendor_sla']
    
    # Calculate metrics by supplier
    supplier_metrics = shipments.groupby('supplier_id').agg({
        'shipment_id': 'count',
        'delay_days': ['mean', 'std'],
        'qty_expected': 'sum',
        'qty_received': 'sum'
    }).reset_index()
    supplier_metrics.columns = [
        'supplier_id', 'total_shipments', 'avg_delay', 
        'delay_std', 'total_expected', 'total_received'
    ]
    
    # On-time percentage
    on_time = shipments[shipments['delay_days'] == 0].groupby('supplier_id').size()
    on_time = on_time.reset_index(name='on_time_count')
    supplier_metrics = supplier_metrics.merge(on_time, on='supplier_id', how='left')
    supplier_metrics['on_time_count'] = supplier_metrics['on_time_count'].fillna(0)
    supplier_metrics['on_time_pct'] = (
        supplier_metrics['on_time_count'] / supplier_metrics['total_shipments'] * 100
    )
    
    # Fill rate
    supplier_metrics['fill_rate'] = (
        supplier_metrics['total_received'] / supplier_metrics['total_expected'] * 100
    )
    
    # Delay score (inverse of average delay, scaled 0-100)
    max_delay = supplier_metrics['avg_delay'].max()
    supplier_metrics['delay_score'] = (
        100 - (supplier_metrics['avg_delay'] / max_delay * 100) 
        if max_delay > 0 else 100
    )
    
    # Consistency score (inverse of delay std, scaled 0-100)
    supplier_metrics['delay_std'] = supplier_metrics['delay_std'].fillna(0)
    max_std = supplier_metrics['delay_std'].max()
    supplier_metrics['consistency'] = (
        100 - (supplier_metrics['delay_std'] / max_std * 100) 
        if max_std > 0 else 100
    )
    
    # Calculate reliability score using weights
    w = SUPPLIER_SCORE_WEIGHTS
    supplier_metrics['reliability_score'] = (
        supplier_metrics['on_time_pct'] * w['on_time'] +
        supplier_metrics['fill_rate'] * w['fill_rate'] +
        supplier_metrics['delay_score'] * w['delay_score'] +
        supplier_metrics['consistency'] * w['consistency']
    )
    supplier_metrics['reliability_score'] = np.round(supplier_metrics['reliability_score'], 1)
    
    # Merge with supplier info and SLA
    result = supplier_metrics.merge(
        suppliers[['supplier_id', 'supplier_name', 'country', 'lead_time_days']], 
        on='supplier_id'
    )
    result = result.merge(
        vendor_sla[['supplier_id', 'target_on_time_pct', 'penalty_per_day_late']], 
        on='supplier_id', 
        how='left'
    )
    
    # SLA breach flag
    result['sla_breach'] = result['on_time_pct'] < result['target_on_time_pct']
    
    return result


def get_dq_scores(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Calculate data quality scores using Profile B weights.
    
    Dimensions:
        - Completeness (30%): Percentage of non-null values
        - Validity (25%): Values conforming to business rules
        - Consistency (20%): Cross-field validation
        - Uniqueness (15%): Absence of duplicates
        - Timeliness (10%): Data freshness
    
    Returns:
        DataFrame with per-table and per-dimension scores
    """
    tables_to_check = ['products', 'sales', 'inventory', 'invoices', 'suppliers', 'shipments']
    
    scores = []
    for table_name in tables_to_check:
        df = data[table_name]
        
        # Completeness: % of non-null values
        completeness = (1 - df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100
        
        # Validity: Check for reasonable values (simplified)
        validity = 100  # Start at 100, deduct for issues
        if 'revenue' in df.columns:
            invalid_revenue = (df['revenue'] < 0).sum()
            validity -= (invalid_revenue / len(df) * 100) if len(df) > 0 else 0
        if 'qty' in df.columns:
            invalid_qty = (df['qty'] <= 0).sum()
            validity -= (invalid_qty / len(df) * 50) if len(df) > 0 else 0
        validity = max(validity, 0)
        
        # Consistency: Cross-field validation
        consistency = 100
        if 'revenue' in df.columns and 'qty' in df.columns and 'unit_price' in df.columns:
            expected_rev = df['qty'] * df['unit_price']
            inconsistent = (np.abs(df['revenue'] - expected_rev) > 0.01).sum()
            consistency = (1 - inconsistent / len(df)) * 100 if len(df) > 0 else 100
        
        # Uniqueness: Check for duplicates on key columns
        uniqueness = 100
        if table_name == 'products':
            dup_count = df.duplicated(subset=['sku']).sum()
            uniqueness = (1 - dup_count / len(df)) * 100 if len(df) > 0 else 100
        elif table_name == 'suppliers':
            dup_count = df.duplicated(subset=['supplier_name']).sum()
            uniqueness = (1 - dup_count / len(df)) * 100 if len(df) > 0 else 100
        
        # Timeliness: Check data freshness
        timeliness = 100
        if 'date' in df.columns:
            latest = df['date'].max()
            days_old = (datetime.now() - pd.Timestamp(latest)).days if pd.notna(latest) else 999
            timeliness = max(0, 100 - days_old * 2)  # Lose 2 points per day old
        elif 'last_updated' in df.columns:
            latest = pd.to_datetime(df['last_updated']).max()
            days_old = (datetime.now() - latest).days if pd.notna(latest) else 999
            timeliness = max(0, 100 - days_old * 5)
        
        # Calculate weighted score (Profile B)
        w = DQ_WEIGHTS
        weighted_score = (
            completeness * w['completeness'] +
            validity * w['validity'] +
            consistency * w['consistency'] +
            uniqueness * w['uniqueness'] +
            timeliness * w['timeliness']
        )
        
        scores.append({
            'table': table_name,
            'row_count': len(df),
            'completeness': round(completeness, 1),
            'validity': round(validity, 1),
            'consistency': round(consistency, 1),
            'uniqueness': round(uniqueness, 1),
            'timeliness': round(timeliness, 1),
            'overall_score': round(weighted_score, 1)
        })
    
    return pd.DataFrame(scores)


def get_inventory_turnover(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Calculate inventory turnover by category"""
    sales = data['sales']
    products = data['products']
    
    # Ensure category exists
    if 'category' not in products.columns:
        categories = ["Grocery", "Dairy", "Frozen", "Produce", "Meat", 
                      "Bakery", "Beverages", "Snacks", "Health", "Household"]
        products = products.copy()
        products['category'] = [categories[i % len(categories)] for i in range(len(products))]
    
    if 'category' not in sales.columns:
        sales = sales.merge(products[['product_id', 'category']], on='product_id', how='left')
    
    if 'stock_level' not in products.columns:
        products = products.copy()
        products['stock_level'] = np.random.randint(10, 300, len(products))
    
    sales_by_cat = sales.groupby('category')['cogs'].sum()
    inv_by_cat = products.groupby('category').apply(
        lambda x: (x['stock_level'] * x['unit_cost']).sum() 
        if 'stock_level' in x.columns else x['unit_cost'].sum() * 50
    )
    
    turnover = (sales_by_cat / inv_by_cat * 4).reset_index()  # Annualized
    turnover.columns = ['category', 'turnover']
    turnover = turnover.sort_values('turnover', ascending=False)
    turnover['turnover'] = turnover['turnover'].fillna(0)
    
    return turnover


def get_pricing_anomalies(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Identify pricing anomalies - negative and low margins"""
    products = data['products'].copy()
    products['calc_margin'] = (
        (products['unit_price'] - products['unit_cost']) / products['unit_cost'] * 100
    )
    
    negative_margins = products[products['calc_margin'] < 0]
    low_margins = products[(products['calc_margin'] >= 0) & (products['calc_margin'] < 10)]
    
    stock_col = 'stock_level' if 'stock_level' in products.columns else None
    if stock_col:
        negative_loss = (
            negative_margins[stock_col] * 
            (negative_margins['unit_cost'] - negative_margins['unit_price'])
        ).sum()
    else:
        negative_loss = (
            (negative_margins['unit_cost'] - negative_margins['unit_price']).sum() * 50
        )
    
    return {
        'negative': negative_margins,
        'low': low_margins,
        'negative_loss': negative_loss
    }

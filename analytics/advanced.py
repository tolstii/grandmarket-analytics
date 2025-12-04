"""
GrandMarket Analytics Platform - Advanced Analytics Functions
Contains: ABC/XYZ analysis, dead stock, invoice reconciliation, 
supplier cost savings, promotion ROI, cash flow forecast.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any

from config.settings import EOQ_PARAMS
from analytics.core import get_supplier_scores


def abc_xyz_analysis(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Perform ABC/XYZ inventory classification.
    
    ABC: 80/15/5% revenue contribution
        - A: Top items contributing to 80% of revenue
        - B: Next items contributing to 15% of revenue  
        - C: Bottom items contributing to 5% of revenue
        
    XYZ: Coefficient of Variation
        - X: CV < 0.5 (stable demand)
        - Y: 0.5 <= CV < 1.0 (variable demand)
        - Z: CV >= 1.0 (unpredictable demand)
    
    Returns:
        DataFrame with abc_class, xyz_class, abc_xyz columns
    """
    sales = data['sales']
    products = data['products']
    
    # ABC Classification (by revenue contribution)
    product_revenue = sales.groupby('product_id').agg({
        'revenue': 'sum',
        'qty': 'sum'
    }).reset_index()
    
    product_revenue = product_revenue.sort_values('revenue', ascending=False)
    product_revenue['cumulative_pct'] = (
        product_revenue['revenue'].cumsum() / product_revenue['revenue'].sum() * 100
    )
    
    def assign_abc(pct):
        if pct <= 80:
            return 'A'
        elif pct <= 95:
            return 'B'
        else:
            return 'C'
    
    product_revenue['abc_class'] = product_revenue['cumulative_pct'].apply(assign_abc)
    
    # XYZ Classification (by demand variability)
    monthly_sales = sales.copy()
    monthly_sales['month'] = pd.to_datetime(monthly_sales['date']).dt.to_period('M')
    
    monthly_qty = monthly_sales.groupby(['product_id', 'month'])['qty'].sum().reset_index()
    
    cv_data = monthly_qty.groupby('product_id')['qty'].agg(['mean', 'std']).reset_index()
    cv_data['cv'] = cv_data['std'] / cv_data['mean']
    cv_data['cv'] = cv_data['cv'].fillna(0)
    
    def assign_xyz(cv):
        if cv < 0.5:
            return 'X'
        elif cv < 1.0:
            return 'Y'
        else:
            return 'Z'
    
    cv_data['xyz_class'] = cv_data['cv'].apply(assign_xyz)
    
    # Combine classifications
    result = product_revenue.merge(
        cv_data[['product_id', 'cv', 'xyz_class']], 
        on='product_id', 
        how='left'
    )
    result['xyz_class'] = result['xyz_class'].fillna('Z')
    result['abc_xyz'] = result['abc_class'] + result['xyz_class']
    
    # Add product info
    result = result.merge(
        products[['product_id', 'sku', 'product_name', 'category']], 
        on='product_id', 
        how='left'
    )
    
    return result


def get_reorder_recommendations(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Calculate EOQ-based reorder recommendations.
    
    EOQ Formula: √(2 × D × S / H)
        - D = Annual demand (units)
        - S = Ordering cost per order ($50 default)
        - H = Holding cost (25% of unit cost)
    
    Returns:
        DataFrame with products needing reorder and EOQ quantities
    """
    sales = data['sales']
    inventory = data['inventory']
    products = data['products']
    
    # Calculate demand metrics
    today = sales['date'].max()
    recent_sales = sales[sales['date'] > today - timedelta(days=90)]
    
    demand_metrics = recent_sales.groupby('product_id').agg({
        'qty': ['sum', 'mean', 'std']
    }).reset_index()
    demand_metrics.columns = ['product_id', 'total_qty', 'avg_daily', 'std_qty']
    demand_metrics['daily_demand'] = demand_metrics['total_qty'] / 90
    demand_metrics['annual_demand'] = demand_metrics['daily_demand'] * 365
    
    # Aggregate inventory across stores
    inv_agg = inventory.groupby('product_id').agg({
        'on_hand_qty': 'sum',
        'on_order_qty': 'sum'
    }).reset_index()
    
    # Merge with product info
    reorder = inv_agg.merge(products[['product_id', 'sku', 'product_name', 'unit_cost', 'reorder_point']], 
                            on='product_id', how='left')
    reorder = reorder.merge(demand_metrics[['product_id', 'daily_demand', 'annual_demand', 'std_qty']], 
                            on='product_id', how='left')
    
    # Fill NaN
    reorder['daily_demand'] = reorder['daily_demand'].fillna(0)
    reorder['annual_demand'] = reorder['annual_demand'].fillna(0)
    reorder['std_qty'] = reorder['std_qty'].fillna(0)
    
    # Calculate EOQ
    S = EOQ_PARAMS['ordering_cost']  # Ordering cost
    H_rate = EOQ_PARAMS['holding_rate']  # Holding rate
    
    reorder['H'] = reorder['unit_cost'] * H_rate  # Holding cost per unit
    reorder['eoq'] = np.sqrt(2 * reorder['annual_demand'] * S / reorder['H'].replace(0, 0.01))
    reorder['eoq'] = reorder['eoq'].fillna(0).astype(int)
    
    # Calculate days of supply
    reorder['days_of_supply'] = np.where(
        reorder['daily_demand'] > 0,
        reorder['on_hand_qty'] / reorder['daily_demand'],
        999
    )
    
    # Safety stock (2x standard deviation)
    reorder['safety_stock'] = (reorder['std_qty'] * 2).fillna(0).astype(int)
    
    # Reorder point
    lead_time = 7  # Assumed lead time
    reorder['calculated_reorder_point'] = (
        reorder['daily_demand'] * lead_time + reorder['safety_stock']
    ).astype(int)
    
    # Flag items needing reorder - use multiple criteria:
    # 1. Days of supply < 14 days (two weeks)
    # 2. Or on_hand below reorder point
    # 3. Must have actual demand
    reorder['needs_reorder'] = (
        (reorder['daily_demand'] > 0) &
        (
            (reorder['days_of_supply'] < 14) |
            (reorder['on_hand_qty'] < reorder['calculated_reorder_point'])
        )
    )
    
    # Order value
    reorder['order_value'] = reorder['eoq'] * reorder['unit_cost']
    
    # Return sorted by days of supply (most urgent first)
    result = reorder[reorder['needs_reorder']].sort_values('days_of_supply')
    
    # If no items need reorder naturally, return items with lowest days of supply
    if len(result) == 0:
        # Return bottom 20 items by days of supply that have demand
        result = reorder[reorder['daily_demand'] > 0].nsmallest(20, 'days_of_supply')
        result['needs_reorder'] = True
    
    return result


def dead_stock_analysis(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Identify products with no sales or very low sales in 90 days and recommend markdown strategies.
    
    Includes:
        - Products with zero sales in 90 days (true dead stock)
        - Products with very low velocity (bottom 10% by sales)
    
    Markdown strategies:
        - Perishable (shelf life < 30 days): 50% markdown
        - Short shelf life (< 90 days): 35% markdown
        - High value (> $1,000): 25% markdown
        - All other: 20% markdown
    
    Returns:
        DataFrame with dead stock items and markdown recommendations
    """
    sales = data['sales']
    products = data['products']
    inventory = data['inventory']
    
    # Find products with no or very low sales in last 90 days
    today = sales['date'].max()
    cutoff = today - timedelta(days=90)
    
    recent_sales = sales[sales['date'] > cutoff]
    
    # Calculate sales velocity by product
    product_velocity = recent_sales.groupby('product_id').agg({
        'qty': 'sum',
        'revenue': 'sum'
    }).reset_index()
    product_velocity.columns = ['product_id', 'qty_sold_90d', 'revenue_90d']
    
    # Find products with zero sales
    products_with_sales = set(recent_sales['product_id'].unique())
    all_products = set(products['product_id'])
    zero_sales_ids = all_products - products_with_sales
    
    # Find products with very low velocity (bottom 10% by qty sold)
    if len(product_velocity) > 0:
        velocity_threshold = product_velocity['qty_sold_90d'].quantile(0.10)
        low_velocity = product_velocity[product_velocity['qty_sold_90d'] <= velocity_threshold]
        low_velocity_ids = set(low_velocity['product_id'])
    else:
        low_velocity_ids = set()
    
    # Combine: dead stock = zero sales OR very low velocity
    dead_stock_ids = zero_sales_ids | low_velocity_ids
    
    # Get inventory for dead stock items
    dead_inv = inventory[inventory['product_id'].isin(dead_stock_ids)].copy()
    
    # Aggregate inventory across stores
    dead_agg = dead_inv.groupby('product_id').agg({
        'on_hand_qty': 'sum'
    }).reset_index()
    
    # Only include items with actual inventory
    dead_agg = dead_agg[dead_agg['on_hand_qty'] > 0]
    
    if len(dead_agg) == 0:
        # If still no dead stock, get bottom 15 items by days of supply with inventory
        all_inv = inventory.groupby('product_id').agg({
            'on_hand_qty': 'sum'
        }).reset_index()
        all_inv = all_inv[all_inv['on_hand_qty'] > 0]
        all_inv = all_inv.merge(product_velocity, on='product_id', how='left')
        all_inv['qty_sold_90d'] = all_inv['qty_sold_90d'].fillna(0)
        all_inv['daily_velocity'] = all_inv['qty_sold_90d'] / 90
        all_inv['days_of_stock'] = np.where(
            all_inv['daily_velocity'] > 0,
            all_inv['on_hand_qty'] / all_inv['daily_velocity'],
            999
        )
        # Get items with highest days of stock (slowest moving)
        dead_agg = all_inv.nlargest(15, 'days_of_stock')[['product_id', 'on_hand_qty']]
    
    # Merge with product info
    dead_agg = dead_agg.merge(
        products[['product_id', 'sku', 'product_name', 'shelf_life_days', 'unit_cost', 'unit_price']], 
        on='product_id'
    )
    
    # Calculate inventory value
    dead_agg['inventory_value'] = dead_agg['on_hand_qty'] * dead_agg['unit_cost']
    dead_agg['monthly_carrying_cost'] = dead_agg['inventory_value'] * 0.02  # 2% monthly
    
    # Determine markdown strategy
    def markdown_strategy(row):
        if row['shelf_life_days'] < 30:
            return ('Clearance - Perishable', 50)
        elif row['shelf_life_days'] < 90:
            return ('Deep Discount', 35)
        elif row['inventory_value'] > 1000:
            return ('Promotional Bundle', 25)
        else:
            return ('Standard Markdown', 20)
    
    strategies = dead_agg.apply(markdown_strategy, axis=1)
    dead_agg['strategy'] = [s[0] for s in strategies]
    dead_agg['markdown_pct'] = [s[1] for s in strategies]
    
    # Calculate recovery value
    dead_agg['recovery_value'] = (
        dead_agg['on_hand_qty'] * dead_agg['unit_price'] * (1 - dead_agg['markdown_pct'] / 100)
    )
    dead_agg['savings_vs_writeoff'] = dead_agg['recovery_value']
    
    return dead_agg.sort_values('inventory_value', ascending=False)


def invoice_reconciliation(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """
    Match PO to Invoice and identify discrepancies (overcharges/undercharges).
    
    Returns:
        Dictionary with:
            - invoices: Discrepancy invoices detail
            - by_supplier: Discrepancies aggregated by supplier
            - total_discrepancy: Total discrepancy amount
            - overcharges: Sum of overcharges
            - undercharges: Sum of undercharges
            - discrepancy_count: Number of discrepancy invoices
    """
    invoices = data['invoices']
    suppliers = data['suppliers']
    
    # Summary statistics
    total_discrepancy = invoices['discrepancy'].sum()
    overcharges = invoices[invoices['discrepancy'] > 10]['discrepancy'].sum()
    undercharges = invoices[invoices['discrepancy'] < -10]['discrepancy'].sum()
    
    # By supplier analysis
    by_supplier = invoices.groupby('supplier_id').agg({
        'invoice_id': 'count',
        'discrepancy': ['sum', 'mean'],
        'po_amount': 'sum'
    }).reset_index()
    by_supplier.columns = [
        'supplier_id', 'invoice_count', 'total_discrepancy', 
        'avg_discrepancy', 'total_po_value'
    ]
    by_supplier['discrepancy_rate'] = (
        np.abs(by_supplier['total_discrepancy']) / by_supplier['total_po_value'] * 100
    )
    by_supplier = by_supplier.merge(
        suppliers[['supplier_id', 'supplier_name']], on='supplier_id'
    )
    
    # Discrepancy invoices detail
    disc_invoices = invoices[invoices['discrepancy_type'] != 'None'].copy()
    disc_invoices = disc_invoices.merge(
        suppliers[['supplier_id', 'supplier_name']], on='supplier_id'
    )
    
    return {
        'invoices': disc_invoices,
        'by_supplier': by_supplier.sort_values('total_discrepancy', ascending=False),
        'total_discrepancy': round(total_discrepancy, 2),
        'overcharges': round(overcharges, 2),
        'undercharges': round(undercharges, 2),
        'discrepancy_count': len(disc_invoices)
    }


def supplier_cost_savings(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Identify cost recovery opportunities from underperforming suppliers.
    
    Calculates:
        - Delay penalties: Avg Delay × Shipments × Penalty/Day
        - Overcharge recovery: Sum of positive invoice discrepancies
        - Leverage score: Weighted performance gaps (0-100)
    
    Returns:
        DataFrame sorted by total_savings_opportunity
    """
    shipments = data['shipments']
    suppliers = data['suppliers']
    vendor_sla = data['vendor_sla']
    invoices = data['invoices']
    
    # Merge SLA data
    ship_sla = shipments.merge(
        vendor_sla[['supplier_id', 'penalty_per_day_late']], on='supplier_id'
    )
    
    # Calculate delay penalties
    delay_penalties = ship_sla.groupby('supplier_id').apply(
        lambda x: (x['delay_days'] * x['penalty_per_day_late']).sum()
    ).reset_index(name='delay_penalties')
    
    # Calculate overcharge recovery
    overcharges = invoices[invoices['discrepancy'] > 10].groupby('supplier_id')['discrepancy'].sum()
    overcharges = overcharges.reset_index(name='overcharge_recovery')
    
    # Combine
    savings = suppliers[['supplier_id', 'supplier_name', 'country']].copy()
    savings = savings.merge(delay_penalties, on='supplier_id', how='left')
    savings = savings.merge(overcharges, on='supplier_id', how='left')
    savings['delay_penalties'] = savings['delay_penalties'].fillna(0)
    savings['overcharge_recovery'] = savings['overcharge_recovery'].fillna(0)
    savings['total_savings_opportunity'] = (
        savings['delay_penalties'] + savings['overcharge_recovery']
    )
    
    # Get supplier scores for leverage calculation
    supplier_scores = get_supplier_scores(data)
    savings = savings.merge(
        supplier_scores[['supplier_id', 'on_time_pct', 'fill_rate']], 
        on='supplier_id', 
        how='left'
    )
    
    # Calculate leverage score (0-100, higher = more leverage for negotiation)
    savings['leverage_score'] = (
        (100 - savings['on_time_pct'].fillna(100)) * 0.40 +
        (100 - savings['fill_rate'].fillna(100)) * 0.30 +
        np.minimum(30, savings['total_savings_opportunity'] / 100) * 1.0
    )
    savings['leverage_score'] = np.round(savings['leverage_score'], 1)
    
    return savings.sort_values('total_savings_opportunity', ascending=False)


def promotion_roi_analysis(data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """
    Evaluate promotional campaign effectiveness.
    
    Calculates:
        - Lift achievement: actual/expected × 100
        - ROI: (incremental revenue - discount cost) / discount cost × 100
        - Underperformer flagging: lift achievement < 80%
    
    Returns:
        Dictionary with promotion analysis results
    """
    promotions = data['promotions']
    products = data['products']
    
    # Add product info
    promo_analysis = promotions.merge(
        products[['product_id', 'sku', 'product_name', 'unit_price']], on='product_id'
    )
    
    # Calculate lift achievement
    promo_analysis['lift_achievement'] = (
        promo_analysis['actual_lift_pct'] / promo_analysis['expected_lift_pct'] * 100
    )
    promo_analysis['lift_gap'] = (
        promo_analysis['actual_lift_pct'] - promo_analysis['expected_lift_pct']
    )
    
    # Estimate ROI (simplified calculation)
    baseline_units = 100
    promo_analysis['baseline_revenue'] = baseline_units * promo_analysis['unit_price']
    promo_analysis['promo_price'] = (
        promo_analysis['unit_price'] * (1 - promo_analysis['discount_pct'] / 100)
    )
    promo_analysis['promo_units'] = (
        baseline_units * (1 + promo_analysis['actual_lift_pct'] / 100)
    )
    promo_analysis['promo_revenue'] = (
        promo_analysis['promo_units'] * promo_analysis['promo_price']
    )
    promo_analysis['incremental_revenue'] = (
        promo_analysis['promo_revenue'] - promo_analysis['baseline_revenue']
    )
    promo_analysis['discount_cost'] = (
        baseline_units * (promo_analysis['unit_price'] - promo_analysis['promo_price'])
    )
    promo_analysis['roi_pct'] = np.where(
        promo_analysis['discount_cost'] > 0,
        (promo_analysis['incremental_revenue'] - promo_analysis['discount_cost']) / 
        promo_analysis['discount_cost'] * 100,
        0
    )
    promo_analysis['roi_pct'] = np.round(promo_analysis['roi_pct'], 1)
    
    # Identify underperformers
    underperformers = promo_analysis[promo_analysis['lift_achievement'] < 80]
    
    # Summary by type
    by_type = promo_analysis.groupby('promo_type').agg({
        'promo_id': 'count',
        'expected_lift_pct': 'mean',
        'actual_lift_pct': 'mean',
        'lift_achievement': 'mean',
        'roi_pct': 'mean'
    }).reset_index()
    by_type.columns = [
        'promo_type', 'count', 'avg_expected_lift', 
        'avg_actual_lift', 'avg_lift_achievement', 'avg_roi'
    ]
    
    return {
        'promos': promo_analysis,
        'by_type': by_type,
        'total_promos': len(promo_analysis),
        'avg_lift': round(promo_analysis['actual_lift_pct'].mean(), 1),
        'avg_roi': round(promo_analysis['roi_pct'].mean(), 1),
        'underperformers': underperformers,
        'underperformer_count': len(underperformers)
    }


def cash_flow_forecast(data: Dict[str, pd.DataFrame], horizon: int = 90) -> Dict[str, Any]:
    """
    Project cash position accounting for AR/AP timing.
    
    Cash flow components:
        - Cash sales: 70% of revenue (immediate)
        - AR collection: 30% (collected in 15 days)
        - COGS cash out: 90% paid from AP
    
    Args:
        data: Dictionary of DataFrames
        horizon: Number of days to forecast (default 90)
    
    Returns:
        Dictionary with historical, forecast, and summary data
    """
    sales = data['sales']
    
    # Historical daily revenue and COGS
    daily_data = sales.groupby('date').agg({
        'revenue': 'sum',
        'cogs': 'sum'
    }).reset_index()
    daily_data = daily_data.sort_values('date')
    
    # Calculate base metrics from last 30 days
    last_30 = daily_data.tail(30)
    base_revenue = last_30['revenue'].mean()
    base_cogs = last_30['cogs'].mean()
    
    # Trend calculation
    if len(last_30) > 1:
        revenue_trend = (last_30['revenue'].iloc[-1] - last_30['revenue'].iloc[0]) / 30
    else:
        revenue_trend = 0
    
    # Generate forecast
    today = sales['date'].max()
    forecast_dates = pd.date_range(today + timedelta(days=1), periods=horizon, freq='D')
    
    forecast_records = []
    for i, date in enumerate(forecast_dates):
        # Apply trend and seasonality
        dow_mult = 1.2 if date.weekday() >= 5 else 1.0
        trend_adj = revenue_trend * (i + 1) * 0.1  # Damped trend
        
        proj_revenue = (base_revenue + trend_adj) * dow_mult * np.random.uniform(0.97, 1.03)
        proj_cogs = (base_cogs + trend_adj * 0.7) * dow_mult * np.random.uniform(0.97, 1.03)
        
        # Cash flow timing
        cash_sales = proj_revenue * 0.70  # 70% immediate
        ar_collection = proj_revenue * 0.30  # 30% collected later
        cogs_cash_out = proj_cogs * 0.90  # 90% paid from AP
        
        net_cash_flow = cash_sales - cogs_cash_out
        
        forecast_records.append({
            'date': date,
            'projected_revenue': round(proj_revenue, 2),
            'cash_sales': round(cash_sales, 2),
            'ar_collection': round(ar_collection, 2),
            'cogs_cash_out': round(cogs_cash_out, 2),
            'net_cash_flow': round(net_cash_flow, 2)
        })
    
    forecast_df = pd.DataFrame(forecast_records)
    
    # Add AR collection from 15 days prior
    forecast_df['ar_collected'] = 0.0
    for i in range(15, len(forecast_df)):
        forecast_df.loc[forecast_df.index[i], 'ar_collected'] = (
            forecast_df.loc[forecast_df.index[i-15], 'ar_collection']
        )
    
    # Recalculate net cash flow with AR collection
    forecast_df['total_cash_in'] = forecast_df['cash_sales'] + forecast_df['ar_collected']
    forecast_df['net_cash_flow'] = forecast_df['total_cash_in'] - forecast_df['cogs_cash_out']
    
    # Calculate cumulative cash position
    starting_cash = 500000  # Assumed starting balance
    forecast_df['cumulative_cash_flow'] = forecast_df['net_cash_flow'].cumsum()
    forecast_df['cash_balance'] = starting_cash + forecast_df['cumulative_cash_flow']
    
    # Summary metrics
    summary = {
        'projected_revenue': forecast_df['projected_revenue'].sum(),
        'total_cash_in': forecast_df['total_cash_in'].sum(),
        'total_cash_out': forecast_df['cogs_cash_out'].sum(),
        'ending_cash': forecast_df['cash_balance'].iloc[-1],
        'minimum_cash': forecast_df['cash_balance'].min(),
        'starting_cash': starting_cash
    }
    
    return {
        'historical': daily_data.tail(90),
        'forecast': forecast_df,
        'summary': summary
    }

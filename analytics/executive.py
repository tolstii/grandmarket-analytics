"""
GrandMarket Analytics Platform - Executive Forecasting Analytics
Strategic forecasts for CEO and CFO decision-making.

Phase 1 Implementation:
1. Scenario-Based P&L Forecast
2. Working Capital & Cash Conversion Cycle
3. Same-Store Sales Growth Prediction
4. Revenue at Risk Analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class Scenario:
    """Represents a forecast scenario"""
    name: str
    revenue_multiplier: float
    cogs_multiplier: float
    opex_multiplier: float
    description: str
    probability: float  # Probability weight for expected value calc


# Define standard scenarios
SCENARIOS = {
    'base': Scenario(
        name='Base Case',
        revenue_multiplier=1.0,
        cogs_multiplier=1.0,
        opex_multiplier=1.0,
        description='Current trajectory continues with normal seasonality',
        probability=0.50
    ),
    'upside': Scenario(
        name='Upside',
        revenue_multiplier=1.15,
        cogs_multiplier=1.10,
        opex_multiplier=1.05,
        description='Strong demand, successful promotions, market share gains',
        probability=0.20
    ),
    'downside': Scenario(
        name='Downside',
        revenue_multiplier=0.90,
        cogs_multiplier=0.95,
        opex_multiplier=1.02,
        description='Soft demand, increased competition, margin pressure',
        probability=0.20
    ),
    'stress': Scenario(
        name='Stress Test',
        revenue_multiplier=0.75,
        cogs_multiplier=1.05,
        opex_multiplier=1.10,
        description='Recession scenario: demand collapse, cost inflation',
        probability=0.10
    )
}


def scenario_pnl_forecast(
    data: Dict[str, pd.DataFrame],
    horizon_months: int = 12
) -> Dict:
    """
    Generate scenario-based P&L forecasts for CFO analysis.
    
    Returns forecasts for Base, Upside, Downside, and Stress scenarios
    with monthly granularity and key financial metrics.
    """
    sales = data['sales'].copy()
    stores = data['stores'].copy()
    
    # Calculate historical baseline (last 12 months)
    sales['date'] = pd.to_datetime(sales['date'])
    max_date = sales['date'].max()
    year_ago = max_date - timedelta(days=365)
    recent_sales = sales[sales['date'] >= year_ago]
    
    # Monthly aggregation
    recent_sales['month'] = recent_sales['date'].dt.to_period('M')
    monthly = recent_sales.groupby('month').agg({
        'revenue': 'sum',
        'cogs': 'sum',
        'gross_profit': 'sum'
    }).reset_index()
    
    # Calculate averages and trends
    avg_monthly_revenue = monthly['revenue'].mean()
    avg_monthly_cogs = monthly['cogs'].mean()
    avg_monthly_gp = monthly['gross_profit'].mean()
    
    # Estimate operating expenses (rent + 15% of revenue for other opex)
    total_monthly_rent = stores['monthly_rent'].sum()
    avg_opex = total_monthly_rent + (avg_monthly_revenue * 0.15)
    
    # Calculate trend (simple linear)
    if len(monthly) >= 6:
        x = np.arange(len(monthly))
        revenue_trend = np.polyfit(x, monthly['revenue'].values, 1)[0]
        monthly_growth_rate = revenue_trend / avg_monthly_revenue
    else:
        monthly_growth_rate = 0.005  # Default 0.5% monthly growth
    
    # Seasonality factors by month (index 0 = January)
    seasonality = {
        1: 0.85, 2: 0.88, 3: 0.95, 4: 0.98, 5: 1.02, 6: 1.05,
        7: 1.00, 8: 0.98, 9: 1.02, 10: 1.05, 11: 1.15, 12: 1.25
    }
    
    # Generate forecasts for each scenario
    results = {
        'scenarios': {},
        'summary': {},
        'monthly_detail': [],
        'assumptions': {
            'base_monthly_revenue': avg_monthly_revenue,
            'base_monthly_cogs': avg_monthly_cogs,
            'base_monthly_opex': avg_opex,
            'trend_growth_rate': monthly_growth_rate,
            'horizon_months': horizon_months
        }
    }
    
    start_month = max_date.month + 1
    start_year = max_date.year if start_month <= 12 else max_date.year + 1
    if start_month > 12:
        start_month = 1
    
    for scenario_key, scenario in SCENARIOS.items():
        monthly_forecasts = []
        cumulative_revenue = 0
        cumulative_gp = 0
        cumulative_ebitda = 0
        
        for i in range(horizon_months):
            # Calculate forecast month
            forecast_month = ((start_month - 1 + i) % 12) + 1
            forecast_year = start_year + ((start_month - 1 + i) // 12)
            
            # Apply trend and seasonality
            trend_factor = 1 + (monthly_growth_rate * i)
            season_factor = seasonality.get(forecast_month, 1.0)
            
            # Calculate P&L components
            revenue = avg_monthly_revenue * trend_factor * season_factor * scenario.revenue_multiplier
            cogs = avg_monthly_cogs * trend_factor * season_factor * scenario.cogs_multiplier
            gross_profit = revenue - cogs
            opex = avg_opex * scenario.opex_multiplier
            ebitda = gross_profit - opex
            
            # Calculate margins
            gp_margin = (gross_profit / revenue * 100) if revenue > 0 else 0
            ebitda_margin = (ebitda / revenue * 100) if revenue > 0 else 0
            
            monthly_forecasts.append({
                'scenario': scenario.name,
                'month': f"{forecast_year}-{forecast_month:02d}",
                'month_num': i + 1,
                'revenue': revenue,
                'cogs': cogs,
                'gross_profit': gross_profit,
                'gp_margin_pct': gp_margin,
                'opex': opex,
                'ebitda': ebitda,
                'ebitda_margin_pct': ebitda_margin
            })
            
            cumulative_revenue += revenue
            cumulative_gp += gross_profit
            cumulative_ebitda += ebitda
        
        results['scenarios'][scenario_key] = {
            'name': scenario.name,
            'description': scenario.description,
            'probability': scenario.probability,
            'annual_revenue': cumulative_revenue,
            'annual_gross_profit': cumulative_gp,
            'annual_ebitda': cumulative_ebitda,
            'avg_gp_margin': (cumulative_gp / cumulative_revenue * 100) if cumulative_revenue > 0 else 0,
            'avg_ebitda_margin': (cumulative_ebitda / cumulative_revenue * 100) if cumulative_revenue > 0 else 0,
            'monthly': monthly_forecasts
        }
        
        results['monthly_detail'].extend(monthly_forecasts)
    
    # Calculate expected value (probability-weighted)
    expected_revenue = sum(
        results['scenarios'][k]['annual_revenue'] * SCENARIOS[k].probability
        for k in SCENARIOS.keys()
    )
    expected_ebitda = sum(
        results['scenarios'][k]['annual_ebitda'] * SCENARIOS[k].probability
        for k in SCENARIOS.keys()
    )
    
    # Calculate variance and risk metrics
    base_revenue = results['scenarios']['base']['annual_revenue']
    stress_revenue = results['scenarios']['stress']['annual_revenue']
    upside_revenue = results['scenarios']['upside']['annual_revenue']
    
    results['summary'] = {
        'expected_revenue': expected_revenue,
        'expected_ebitda': expected_ebitda,
        'revenue_range': {
            'low': stress_revenue,
            'base': base_revenue,
            'high': upside_revenue
        },
        'downside_risk': base_revenue - stress_revenue,
        'upside_potential': upside_revenue - base_revenue,
        'risk_reward_ratio': (upside_revenue - base_revenue) / (base_revenue - stress_revenue) if (base_revenue - stress_revenue) > 0 else 0
    }
    
    # Convert monthly detail to DataFrame
    results['monthly_df'] = pd.DataFrame(results['monthly_detail'])
    
    return results


def working_capital_analysis(
    data: Dict[str, pd.DataFrame],
    forecast_months: int = 6
) -> Dict:
    """
    Analyze and forecast working capital components and cash conversion cycle.
    
    Key Metrics:
    - Days Sales Outstanding (DSO)
    - Days Inventory Outstanding (DIO)
    - Days Payables Outstanding (DPO)
    - Cash Conversion Cycle (CCC) = DSO + DIO - DPO
    """
    sales = data['sales'].copy()
    inventory = data['inventory'].copy()
    invoices = data['invoices'].copy()
    products = data['products'].copy()
    
    sales['date'] = pd.to_datetime(sales['date'])
    max_date = sales['date'].max()
    
    # Last 90 days for current metrics
    ninety_days_ago = max_date - timedelta(days=90)
    recent_sales = sales[sales['date'] >= ninety_days_ago]
    
    # Calculate daily averages
    daily_revenue = recent_sales['revenue'].sum() / 90
    daily_cogs = recent_sales['cogs'].sum() / 90
    
    # Days Sales Outstanding (DSO)
    # Assume 30% of sales are on credit, collected in 15 days average
    ar_balance = daily_revenue * 0.30 * 15  # Estimated AR
    dso = (ar_balance / daily_revenue) if daily_revenue > 0 else 0
    
    # Days Inventory Outstanding (DIO)
    # Note: inventory already has unit_cost from data generator
    inv_copy = inventory.copy()
    inv_copy['inventory_value'] = inv_copy['on_hand_qty'] * inv_copy['unit_cost']
    total_inventory_value = inv_copy['inventory_value'].sum()
    dio = (total_inventory_value / daily_cogs) if daily_cogs > 0 else 0
    
    # Days Payables Outstanding (DPO)
    # Estimate based on invoice data
    total_payables = invoices['invoice_amount'].sum() * 0.3  # Assume 30% unpaid
    dpo = (total_payables / daily_cogs) if daily_cogs > 0 else 0
    
    # Cash Conversion Cycle
    ccc = dso + dio - dpo
    
    # Working Capital Components
    current_assets = ar_balance + total_inventory_value + (daily_revenue * 5)  # Cash buffer
    current_liabilities = total_payables + (daily_cogs * 10)  # Accrued expenses
    net_working_capital = current_assets - current_liabilities
    
    # Benchmark targets
    benchmarks = {
        'dso_target': 12,  # Industry best practice
        'dio_target': 30,  # Optimal inventory turns
        'dpo_target': 35,  # Leverage supplier terms
        'ccc_target': 7    # Best-in-class retail
    }
    
    # Improvement opportunities (in dollars)
    dso_improvement = max(0, (dso - benchmarks['dso_target']) * daily_revenue)
    dio_improvement = max(0, (dio - benchmarks['dio_target']) * daily_cogs)
    dpo_improvement = max(0, (benchmarks['dpo_target'] - dpo) * daily_cogs)
    total_wc_opportunity = dso_improvement + dio_improvement + dpo_improvement
    
    # Forecast working capital needs
    monthly_forecasts = []
    for i in range(forecast_months):
        # Assume 3% monthly growth in working capital needs
        growth_factor = 1 + (0.03 * i)
        monthly_forecasts.append({
            'month': i + 1,
            'ar_balance': ar_balance * growth_factor,
            'inventory_value': total_inventory_value * growth_factor,
            'ap_balance': total_payables * growth_factor,
            'net_wc': net_working_capital * growth_factor
        })
    
    return {
        'current_metrics': {
            'dso': dso,
            'dio': dio,
            'dpo': dpo,
            'ccc': ccc,
            'daily_revenue': daily_revenue,
            'daily_cogs': daily_cogs
        },
        'working_capital': {
            'accounts_receivable': ar_balance,
            'inventory_value': total_inventory_value,
            'accounts_payable': total_payables,
            'current_assets': current_assets,
            'current_liabilities': current_liabilities,
            'net_working_capital': net_working_capital,
            'wc_ratio': current_assets / current_liabilities if current_liabilities > 0 else 0
        },
        'benchmarks': benchmarks,
        'improvement_opportunity': {
            'dso_improvement': dso_improvement,
            'dio_improvement': dio_improvement,
            'dpo_improvement': dpo_improvement,
            'total_opportunity': total_wc_opportunity,
            'cash_freed_if_optimized': total_wc_opportunity
        },
        'forecast': pd.DataFrame(monthly_forecasts)
    }


def same_store_sales_growth(
    data: Dict[str, pd.DataFrame],
    comparison_periods: int = 12
) -> Dict:
    """
    Calculate and forecast Same-Store Sales (SSS) growth - 
    a key metric for retail health that removes new store effects.
    """
    sales = data['sales'].copy()
    stores = data['stores'].copy()
    
    sales['date'] = pd.to_datetime(sales['date'])
    max_date = sales['date'].max()
    
    # For this POC, all stores are considered "same store" (no new store data)
    # In production, would filter to stores open > 12 months
    
    # Calculate monthly SSS by store
    sales['year_month'] = sales['date'].dt.to_period('M')
    monthly_by_store = sales.groupby(['store_id', 'year_month']).agg({
        'revenue': 'sum',
        'qty': 'sum',
        'gross_profit': 'sum'
    }).reset_index()
    
    # Merge with store info
    monthly_by_store = monthly_by_store.merge(
        stores[['store_id', 'store_name', 'region']],
        on='store_id',
        how='left'
    )
    
    # Calculate YoY growth for each store-month
    monthly_by_store['year_month_str'] = monthly_by_store['year_month'].astype(str)
    monthly_by_store['year'] = monthly_by_store['year_month'].dt.year
    monthly_by_store['month'] = monthly_by_store['year_month'].dt.month
    
    # Pivot to compare years
    growth_data = []
    unique_stores = monthly_by_store['store_id'].unique()
    
    for store_id in unique_stores:
        store_data = monthly_by_store[monthly_by_store['store_id'] == store_id]
        store_name = store_data['store_name'].iloc[0] if len(store_data) > 0 else f"Store {store_id}"
        region = store_data['region'].iloc[0] if len(store_data) > 0 else "Unknown"
        
        for month in range(1, 13):
            current_year = max_date.year
            prior_year = current_year - 1
            
            current = store_data[
                (store_data['year'] == current_year) & 
                (store_data['month'] == month)
            ]['revenue'].sum()
            
            prior = store_data[
                (store_data['year'] == prior_year) & 
                (store_data['month'] == month)
            ]['revenue'].sum()
            
            if prior > 0 and current > 0:
                growth_pct = ((current - prior) / prior) * 100
                growth_data.append({
                    'store_id': store_id,
                    'store_name': store_name,
                    'region': region,
                    'month': month,
                    'current_revenue': current,
                    'prior_revenue': prior,
                    'growth_pct': growth_pct
                })
    
    growth_df = pd.DataFrame(growth_data)
    
    # Calculate aggregate SSS metrics
    if len(growth_df) > 0:
        # Overall company SSS
        total_current = growth_df['current_revenue'].sum()
        total_prior = growth_df['prior_revenue'].sum()
        overall_sss = ((total_current - total_prior) / total_prior * 100) if total_prior > 0 else 0
        
        # By region
        region_sss = growth_df.groupby('region').agg({
            'current_revenue': 'sum',
            'prior_revenue': 'sum'
        }).reset_index()
        region_sss['sss_pct'] = ((region_sss['current_revenue'] - region_sss['prior_revenue']) / 
                                  region_sss['prior_revenue'] * 100)
        
        # By store (trailing 12 months)
        store_sss = growth_df.groupby(['store_id', 'store_name', 'region']).agg({
            'current_revenue': 'sum',
            'prior_revenue': 'sum'
        }).reset_index()
        store_sss['sss_pct'] = ((store_sss['current_revenue'] - store_sss['prior_revenue']) / 
                                 store_sss['prior_revenue'] * 100)
        store_sss = store_sss.sort_values('sss_pct', ascending=False)
        
        # Monthly trend
        monthly_trend = growth_df.groupby('month').agg({
            'current_revenue': 'sum',
            'prior_revenue': 'sum'
        }).reset_index()
        monthly_trend['sss_pct'] = ((monthly_trend['current_revenue'] - monthly_trend['prior_revenue']) / 
                                     monthly_trend['prior_revenue'] * 100)
        
        # Forecast SSS for next 6 months
        recent_sss = growth_df[growth_df['month'] >= max_date.month - 2]['growth_pct'].mean() if len(growth_df) > 0 else 0
        forecast = []
        for i in range(1, 7):
            # Decay toward industry average of 3%
            forecasted_sss = recent_sss * (0.9 ** i) + 3 * (1 - 0.9 ** i)
            forecast.append({
                'month_ahead': i,
                'forecasted_sss_pct': forecasted_sss
            })
    else:
        overall_sss = 0
        region_sss = pd.DataFrame()
        store_sss = pd.DataFrame()
        monthly_trend = pd.DataFrame()
        forecast = []
    
    return {
        'overall_sss': overall_sss,
        'by_region': region_sss,
        'by_store': store_sss,
        'monthly_trend': monthly_trend,
        'forecast': pd.DataFrame(forecast),
        'detail': growth_df,
        'insights': {
            'top_performers': store_sss.head(3).to_dict('records') if len(store_sss) > 0 else [],
            'bottom_performers': store_sss.tail(3).to_dict('records') if len(store_sss) > 0 else [],
            'strongest_region': region_sss.loc[region_sss['sss_pct'].idxmax(), 'region'] if len(region_sss) > 0 else 'N/A',
            'weakest_region': region_sss.loc[region_sss['sss_pct'].idxmin(), 'region'] if len(region_sss) > 0 else 'N/A'
        }
    }


def revenue_at_risk_analysis(
    data: Dict[str, pd.DataFrame]
) -> Dict:
    """
    Quantify revenue exposure from various risk factors:
    - Supplier disruption risk
    - Inventory stockout risk
    - Margin erosion risk
    - Concentration risk (customer/product)
    """
    sales = data['sales'].copy()
    inventory = data['inventory'].copy()
    suppliers = data['suppliers'].copy()
    products = data['products'].copy()
    shipments = data['shipments'].copy()
    
    sales['date'] = pd.to_datetime(sales['date'])
    max_date = sales['date'].max()
    
    # Last 90 days for analysis
    ninety_days = max_date - timedelta(days=90)
    recent_sales = sales[sales['date'] >= ninety_days]
    
    # Total revenue baseline
    total_revenue_90d = recent_sales['revenue'].sum()
    annualized_revenue = total_revenue_90d * 4
    
    risks = {}
    
    # 1. SUPPLIER DISRUPTION RISK
    # Calculate revenue by supplier and assess reliability
    product_supplier = products[['product_id', 'supplier_id']].copy()
    sales_by_supplier = recent_sales.merge(product_supplier, on='product_id', how='left')
    supplier_revenue = sales_by_supplier.groupby('supplier_id')['revenue'].sum().reset_index()
    supplier_revenue = supplier_revenue.merge(suppliers[['supplier_id', 'supplier_name']], on='supplier_id')
    
    # Calculate supplier reliability from shipments
    supplier_reliability = shipments.groupby('supplier_id').agg({
        'delay_days': 'mean',
        'shipment_id': 'count'
    }).reset_index()
    supplier_reliability.columns = ['supplier_id', 'avg_delay', 'shipment_count']
    supplier_reliability['reliability_score'] = 100 - (supplier_reliability['avg_delay'] * 5)
    supplier_reliability['reliability_score'] = supplier_reliability['reliability_score'].clip(0, 100)
    
    supplier_revenue = supplier_revenue.merge(supplier_reliability, on='supplier_id', how='left')
    supplier_revenue['reliability_score'] = supplier_revenue['reliability_score'].fillna(70)
    
    # Risk = Revenue × (1 - Reliability/100) × Impact Factor
    supplier_revenue['risk_factor'] = (100 - supplier_revenue['reliability_score']) / 100
    supplier_revenue['revenue_at_risk'] = supplier_revenue['revenue'] * supplier_revenue['risk_factor'] * 0.5
    
    top_supplier_risks = supplier_revenue.nlargest(10, 'revenue_at_risk')
    supplier_risk_total = supplier_revenue['revenue_at_risk'].sum()
    
    risks['supplier_disruption'] = {
        'total_at_risk': supplier_risk_total,
        'annualized': supplier_risk_total * 4,
        'top_risks': top_supplier_risks[['supplier_name', 'revenue', 'reliability_score', 'revenue_at_risk']].to_dict('records'),
        'risk_pct_of_revenue': (supplier_risk_total / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    }
    
    # 2. INVENTORY STOCKOUT RISK
    # Products with < 7 days of inventory
    inventory_with_product = inventory.merge(products[['product_id', 'product_name', 'unit_price']], on='product_id')
    
    # Calculate daily demand
    daily_demand = recent_sales.groupby('product_id')['qty'].sum() / 90
    daily_demand = daily_demand.reset_index()
    daily_demand.columns = ['product_id', 'daily_demand']
    
    inventory_with_product = inventory_with_product.merge(daily_demand, on='product_id', how='left')
    inventory_with_product['daily_demand'] = inventory_with_product['daily_demand'].fillna(0)
    inventory_with_product['days_of_stock'] = np.where(
        inventory_with_product['daily_demand'] > 0,
        inventory_with_product['on_hand_qty'] / inventory_with_product['daily_demand'],
        999
    )
    
    # Revenue at risk from stockouts
    critical_stock = inventory_with_product[inventory_with_product['days_of_stock'] < 7].copy()
    critical_stock['daily_revenue'] = critical_stock['daily_demand'] * critical_stock['unit_price']
    critical_stock['revenue_at_risk'] = critical_stock['daily_revenue'] * (7 - critical_stock['days_of_stock'])
    
    stockout_risk_total = critical_stock['revenue_at_risk'].sum()
    
    risks['stockout'] = {
        'total_at_risk': stockout_risk_total,
        'annualized': stockout_risk_total * 52,  # Weekly risk annualized
        'products_at_risk': len(critical_stock),
        'top_risks': critical_stock.nlargest(10, 'revenue_at_risk')[
            ['product_name', 'days_of_stock', 'daily_revenue', 'revenue_at_risk']
        ].to_dict('records'),
        'risk_pct_of_revenue': (stockout_risk_total / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    }
    
    # 3. MARGIN EROSION RISK
    # Products with declining or negative margins
    product_margins = recent_sales.groupby('product_id').agg({
        'revenue': 'sum',
        'cogs': 'sum',
        'gross_profit': 'sum'
    }).reset_index()
    product_margins['margin_pct'] = (product_margins['gross_profit'] / product_margins['revenue'] * 100)
    product_margins = product_margins.merge(products[['product_id', 'product_name']], on='product_id')
    
    # Low margin products (< 15%)
    low_margin = product_margins[product_margins['margin_pct'] < 15].copy()
    low_margin['margin_gap'] = 15 - low_margin['margin_pct']
    low_margin['margin_at_risk'] = low_margin['revenue'] * (low_margin['margin_gap'] / 100)
    
    margin_risk_total = low_margin['margin_at_risk'].sum()
    
    risks['margin_erosion'] = {
        'total_at_risk': margin_risk_total,
        'annualized': margin_risk_total * 4,
        'products_affected': len(low_margin),
        'top_risks': low_margin.nlargest(10, 'margin_at_risk')[
            ['product_name', 'revenue', 'margin_pct', 'margin_at_risk']
        ].to_dict('records'),
        'risk_pct_of_revenue': (margin_risk_total / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    }
    
    # 4. CONCENTRATION RISK
    # Product concentration (top 10 products % of revenue)
    product_revenue = recent_sales.groupby('product_id')['revenue'].sum().reset_index()
    product_revenue = product_revenue.sort_values('revenue', ascending=False)
    top_10_revenue = product_revenue.head(10)['revenue'].sum()
    product_concentration = (top_10_revenue / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    
    # Store concentration
    store_revenue = recent_sales.groupby('store_id')['revenue'].sum().reset_index()
    store_revenue = store_revenue.sort_values('revenue', ascending=False)
    top_store_revenue = store_revenue.head(1)['revenue'].sum()
    store_concentration = (top_store_revenue / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    
    # Supplier concentration
    supplier_concentration = (supplier_revenue.head(3)['revenue'].sum() / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
    
    # Concentration risk = excess revenue above 20% threshold
    concentration_risk = max(0, (product_concentration - 20) / 100 * total_revenue_90d)
    
    risks['concentration'] = {
        'product_concentration_pct': product_concentration,
        'store_concentration_pct': store_concentration,
        'supplier_concentration_pct': supplier_concentration,
        'total_at_risk': concentration_risk,
        'annualized': concentration_risk * 4,
        'recommendation': 'Diversify' if product_concentration > 30 else 'Healthy'
    }
    
    # TOTAL REVENUE AT RISK
    total_risk = (
        risks['supplier_disruption']['total_at_risk'] +
        risks['stockout']['total_at_risk'] +
        risks['margin_erosion']['total_at_risk'] +
        risks['concentration']['total_at_risk']
    )
    
    return {
        'summary': {
            'total_revenue_90d': total_revenue_90d,
            'annualized_revenue': annualized_revenue,
            'total_at_risk': total_risk,
            'total_at_risk_annualized': total_risk * 4,
            'risk_pct': (total_risk / total_revenue_90d * 100) if total_revenue_90d > 0 else 0
        },
        'by_category': {
            'Supplier Disruption': risks['supplier_disruption']['total_at_risk'],
            'Stockout Risk': risks['stockout']['total_at_risk'],
            'Margin Erosion': risks['margin_erosion']['total_at_risk'],
            'Concentration': risks['concentration']['total_at_risk']
        },
        'details': risks
    }

"""
GrandMarket Analytics Platform - Synthetic Data Generator
Generates all synthetic data tables for the analytics platform.
Creates ~300K sales records spanning 3 years with realistic patterns.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict

from config.settings import DATA_CONFIG


def generate_comprehensive_data() -> Dict[str, pd.DataFrame]:
    """
    Generate all synthetic data tables for the analytics platform.
    Creates ~300K sales records spanning 3 years with realistic patterns.
    
    Returns:
        Dictionary containing all DataFrames: stores, departments, suppliers,
        products, sales, inventory, purchase_orders, invoices, shipments,
        promotions, vendor_sla, alert_config
    """
    np.random.seed(DATA_CONFIG['random_seed'])
    
    # --- STORES (12 records) ---
    stores = _generate_stores()
    
    # --- DEPARTMENTS (10 records) ---
    departments = _generate_departments()
    
    # --- SUPPLIERS (50 records) ---
    suppliers = _generate_suppliers()
    
    # --- PRODUCTS (500 records) ---
    products = _generate_products()
    
    # --- SALES (~300K records) ---
    sales = _generate_sales(stores, products)
    
    # --- INVENTORY ---
    inventory = _generate_inventory(stores, products)
    
    # --- PURCHASE ORDERS ---
    purchase_orders = _generate_purchase_orders(suppliers, stores)
    
    # --- INVOICES ---
    invoices = _generate_invoices(purchase_orders)
    
    # --- SHIPMENTS ---
    shipments = _generate_shipments(purchase_orders)
    
    # --- PROMOTIONS ---
    promotions = _generate_promotions(products)
    
    # --- VENDOR SLA ---
    vendor_sla = _generate_vendor_sla()
    
    # --- ALERT CONFIG ---
    alert_config = _generate_alert_config()
    
    return {
        'stores': stores,
        'departments': departments,
        'suppliers': suppliers,
        'products': products,
        'sales': sales,
        'inventory': inventory,
        'purchase_orders': purchase_orders,
        'invoices': invoices,
        'shipments': shipments,
        'promotions': promotions,
        'vendor_sla': vendor_sla,
        'alert_config': alert_config
    }


def _generate_stores() -> pd.DataFrame:
    """Generate store data"""
    store_data = [
        (1, "Brooklyn Main", "NYC", 45000, 85000),
        (2, "Queens Central", "NYC", 38000, 72000),
        (3, "Manhattan Express", "NYC", 25000, 120000),
        (4, "Bronx Wholesale", "NYC", 42000, 65000),
        (5, "Newark Hub", "NJ", 50000, 55000),
        (6, "Jersey City", "NJ", 35000, 48000),
        (7, "Albany Store", "NY", 32000, 35000),
        (8, "Buffalo West", "NY", 28000, 32000),
        (9, "Hartford Center", "CT", 30000, 38000),
        (10, "Stamford South", "CT", 26000, 45000),
        (11, "Philadelphia Main", "PA", 48000, 52000),
        (12, "Pittsburgh East", "PA", 33000, 40000),
    ]
    return pd.DataFrame(
        store_data, 
        columns=['store_id', 'store_name', 'region', 'size_sqft', 'monthly_rent']
    )


def _generate_departments() -> pd.DataFrame:
    """Generate department data"""
    dept_data = [
        (1, "Grocery", 0.25), (2, "Dairy", 0.30), (3, "Frozen", 0.28),
        (4, "Produce", 0.35), (5, "Meat & Seafood", 0.32), (6, "Bakery", 0.40),
        (7, "Beverages", 0.28), (8, "Snacks", 0.35), (9, "Health & Beauty", 0.38),
        (10, "Household", 0.30),
    ]
    return pd.DataFrame(dept_data, columns=['dept_id', 'dept_name', 'target_margin'])


def _generate_suppliers() -> pd.DataFrame:
    """Generate supplier data"""
    supplier_names = [
        "FreshFarms Co", "Pacific Goods", "Metro Distributors", "Valley Foods",
        "National Supply", "Quality Imports", "Eastern Trading", "Premier Products",
        "Global Brands", "Local Harvest", "Ocean Fresh", "Mountain Goods",
        "Sunrise Foods", "Sunset Distributors", "Northern Supplies", "Southern Trading",
        "Coastal Imports", "Heartland Foods", "Urban Supply", "Rural Goods",
        "Express Logistics", "Prime Distributors", "Elite Foods", "Standard Supply",
        "Budget Brands", "Premium Products", "Classic Foods", "Modern Trading",
        "Traditional Goods", "Innovative Supply", "Regional Foods", "National Brands",
        "Continental Import", "Domestic Supply", "International Foods", "Local Trading",
        "Fresh Express", "Quick Delivery", "Reliable Supply", "Trusted Foods",
        "Quality First", "Best Value", "Top Choice", "Prime Select",
        "Golden Harvest", "Silver Stream", "Bronze Trading", "Platinum Supply",
        "Diamond Foods", "Crystal Clear"
    ]
    countries = ["USA", "Canada", "Mexico", "China", "Vietnam", 
                 "Thailand", "Italy", "Spain", "Brazil", "India"]
    payment_terms = ["Net 30", "Net 45", "Net 60", "Net 15", "2/10 Net 30"]
    
    return pd.DataFrame({
        'supplier_id': range(1, 51),
        'supplier_name': supplier_names,
        'country': np.random.choice(countries, 50),
        'payment_terms': np.random.choice(payment_terms, 50),
        'lead_time_days': np.random.randint(3, 21, 50)
    })


def _generate_products() -> pd.DataFrame:
    """Generate product data with pricing anomalies"""
    product_prefixes = ["Premium", "Value", "Organic", "Fresh", "Classic", 
                        "Select", "Choice", "Natural", "Gourmet", "Everyday"]
    product_types = ["Item", "Pack", "Bundle", "Box", "Case", 
                     "Unit", "Set", "Kit", "Collection", "Assortment"]
    categories = ["Grocery", "Dairy", "Frozen", "Produce", "Meat", 
                  "Bakery", "Beverages", "Snacks", "Health", "Household"]
    
    n_products = DATA_CONFIG['num_products']
    
    products = pd.DataFrame({
        'product_id': range(1, n_products + 1),
        'sku': [f"SKU-{str(i).zfill(5)}" for i in range(1, n_products + 1)],
        'product_name': [
            f"{np.random.choice(product_prefixes)} {np.random.choice(product_types)} #{i}" 
            for i in range(1, n_products + 1)
        ],
        'category': np.random.choice(categories, n_products),
        'dept_id': np.random.randint(1, 11, n_products),
        'supplier_id': np.random.randint(1, 51, n_products),
        'unit_cost': np.round(np.random.uniform(2, 50, n_products), 2),
        'case_pack': np.random.choice([6, 12, 24, 36, 48], n_products),
        'shelf_life_days': np.random.choice([30, 60, 90, 180, 365, 730], n_products),
        'reorder_point': np.random.randint(10, 100, n_products),
        'price_elasticity': np.round(np.random.uniform(-2.5, -0.5, n_products), 2),
        'stock_level': np.random.randint(0, 300, n_products)
    })
    products['unit_price'] = np.round(
        products['unit_cost'] * np.random.uniform(1.25, 1.65, n_products), 2
    )
    
    # Add pricing anomalies - some products with negative or low margins
    # Negative margin products (8 products - priced below cost)
    negative_margin_ids = np.random.choice(range(0, n_products), size=8, replace=False)
    products.loc[negative_margin_ids, 'unit_price'] = np.round(
        products.loc[negative_margin_ids, 'unit_cost'] * np.random.uniform(0.75, 0.95, 8), 2
    )
    
    # Low margin products (15 products - margin < 10%)
    low_margin_ids = np.random.choice(
        [i for i in range(0, n_products) if i not in negative_margin_ids],
        size=15, replace=False
    )
    products.loc[low_margin_ids, 'unit_price'] = np.round(
        products.loc[low_margin_ids, 'unit_cost'] * np.random.uniform(1.02, 1.08, 15), 2
    )
    
    # Calculate margin percentage
    products['margin_pct'] = np.round(
        (products['unit_price'] - products['unit_cost']) / products['unit_price'] * 100, 2
    )
    
    return products


def _generate_sales(stores: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Generate sales data with seasonality patterns"""
    # Date range: 3 years of data
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=365 * DATA_CONFIG['sales_years'])
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Create dead stock products - 5% of products will have no sales in last 90 days
    n_products = len(products)
    dead_stock_ids = set(np.random.choice(range(1, n_products + 1), size=int(n_products * 0.05), replace=False))
    
    # Create slow-moving products - another 10% will have very low sales
    remaining_ids = set(range(1, n_products + 1)) - dead_stock_ids
    slow_moving_ids = set(np.random.choice(list(remaining_ids), size=int(n_products * 0.10), replace=False))
    
    # Cutoff for recent period (90 days ago)
    recent_cutoff = pd.Timestamp(end_date - timedelta(days=90))
    
    all_sales = []
    
    for date in date_range:
        # Seasonality multipliers
        dow_mult = 1.3 if date.weekday() >= 5 else 1.0  # Weekend uplift
        month_mult = 1 + 0.15 * np.sin((date.month - 1) * np.pi / 6)  # Monthly pattern
        
        # Holiday effect
        holiday_mult = 1.0
        if date.month == 12 and date.day >= 15:
            holiday_mult = 1.4
        elif date.month == 11 and date.day >= 20:
            holiday_mult = 1.4
        
        # Daily transactions
        base_transactions = np.random.randint(150, 350)
        num_transactions = int(base_transactions * dow_mult * month_mult * holiday_mult)
        
        for _ in range(num_transactions):
            store = stores.sample(1, weights=[s/sum(stores['size_sqft']) 
                                              for s in stores['size_sqft']]).iloc[0]
            
            # Filter products for recent period (exclude dead stock)
            if date >= recent_cutoff:
                eligible_products = products[~products['product_id'].isin(dead_stock_ids)]
                # Reduce probability of slow-moving products
                weights = [0.1 if pid in slow_moving_ids else 1.0 for pid in eligible_products['product_id']]
                weights = np.array(weights) / sum(weights)
                product = eligible_products.sample(1, weights=weights).iloc[0]
            else:
                product = products.sample(1).iloc[0]
            
            qty = max(1, int(np.random.exponential(4)))
            
            # Promotional flag
            promo_flag = np.random.random() < 0.12
            discount_pct = np.random.choice([10, 15, 20, 25, 30]) if promo_flag else 0
            
            unit_price = product['unit_price'] * (1 - discount_pct / 100)
            revenue = qty * unit_price
            cogs = qty * product['unit_cost']
            gross_profit = revenue - cogs
            margin_pct = (gross_profit / revenue * 100) if revenue > 0 else 0
            
            all_sales.append({
                'date': date,
                'store_id': store['store_id'],
                'product_id': product['product_id'],
                'dept_id': product['dept_id'],
                'qty': qty,
                'unit_price': round(unit_price, 2),
                'unit_cost': product['unit_cost'],
                'revenue': round(revenue, 2),
                'cogs': round(cogs, 2),
                'promo_flag': promo_flag,
                'discount_pct': discount_pct,
                'gross_profit': round(gross_profit, 2),
                'margin_pct': round(margin_pct, 2)
            })
    
    return pd.DataFrame(all_sales)


def _generate_inventory(stores: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Generate inventory data with realistic stock level distribution"""
    inventory_records = []
    
    # Create different inventory tiers
    # 20% of products will be low stock (reorder candidates)
    # 10% will be very low or out of stock
    n_products = len(products)
    low_stock_ids = set(np.random.choice(range(1, n_products + 1), size=int(n_products * 0.20), replace=False))
    critical_stock_ids = set(np.random.choice(list(low_stock_ids), size=int(len(low_stock_ids) * 0.5), replace=False))
    
    for _, store in stores.iterrows():
        for _, product in products.iterrows():
            if np.random.random() < 0.6:  # 60% of product/store combinations have inventory
                product_id = product['product_id']
                
                # Determine stock level based on product tier
                if product_id in critical_stock_ids:
                    # Critical: 0-15 units
                    on_hand = np.random.randint(0, 15)
                elif product_id in low_stock_ids:
                    # Low stock: 5-40 units
                    on_hand = np.random.randint(5, 40)
                else:
                    # Normal: 20-200 units
                    on_hand = np.random.randint(20, 200)
                
                inventory_records.append({
                    'store_id': store['store_id'],
                    'product_id': product_id,
                    'on_hand_qty': on_hand,
                    'on_order_qty': np.random.randint(0, 50) if np.random.random() < 0.3 else 0,
                    'unit_cost': product['unit_cost'],
                    'last_updated': datetime.now() - timedelta(days=np.random.randint(0, 7))
                })
    return pd.DataFrame(inventory_records)


def _generate_purchase_orders(suppliers: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """Generate purchase order data"""
    n_pos = DATA_CONFIG['num_purchase_orders']
    
    purchase_orders = pd.DataFrame({
        'po_id': range(1, n_pos + 1),
        'supplier_id': np.random.randint(1, 51, n_pos),
        'store_id': np.random.randint(1, 13, n_pos),
        'order_date': [datetime.now() - timedelta(days=np.random.randint(1, 365)) 
                       for _ in range(n_pos)],
        'total_amount': np.round(np.random.uniform(1000, 50000, n_pos), 2),
        'status': np.random.choice(
            ['Delivered', 'In Transit', 'Pending'], 
            n_pos, 
            p=[0.7, 0.2, 0.1]
        )
    })
    return purchase_orders


def _generate_invoices(purchase_orders: pd.DataFrame) -> pd.DataFrame:
    """Generate invoice data with discrepancies"""
    delivered_pos = purchase_orders[purchase_orders['status'] == 'Delivered'].copy()
    
    invoices = pd.DataFrame({
        'invoice_id': range(1, len(delivered_pos) + 1),
        'po_id': delivered_pos['po_id'].values,
        'po_amount': delivered_pos['total_amount'].values,
        'invoice_date': [d + timedelta(days=np.random.randint(1, 10)) 
                         for d in delivered_pos['order_date']]
    })
    
    # Add discrepancies to 15% of invoices
    discrepancy_mask = np.random.random(len(invoices)) < 0.15
    invoices['invoice_amount'] = invoices['po_amount'].copy()
    invoices.loc[discrepancy_mask, 'invoice_amount'] = (
        invoices.loc[discrepancy_mask, 'po_amount'] * 
        np.random.uniform(0.95, 1.08, discrepancy_mask.sum())
    )
    invoices['invoice_amount'] = np.round(invoices['invoice_amount'], 2)
    invoices['discrepancy'] = invoices['invoice_amount'] - invoices['po_amount']
    invoices['discrepancy_type'] = 'None'
    invoices.loc[invoices['discrepancy'] > 10, 'discrepancy_type'] = 'Overcharge'
    invoices.loc[invoices['discrepancy'] < -10, 'discrepancy_type'] = 'Undercharge'
    
    # Add supplier_id to invoices
    po_supplier_map = purchase_orders.set_index('po_id')['supplier_id'].to_dict()
    invoices['supplier_id'] = invoices['po_id'].map(po_supplier_map)
    
    return invoices


def _generate_shipments(purchase_orders: pd.DataFrame) -> pd.DataFrame:
    """Generate shipment data with delays"""
    n_shipments = DATA_CONFIG['num_purchase_orders']
    
    shipments = pd.DataFrame({
        'shipment_id': range(1, n_shipments + 1),
        'po_id': purchase_orders['po_id'].values,
        'supplier_id': purchase_orders['supplier_id'].values,
        'expected_date': [d + timedelta(days=np.random.randint(5, 15)) 
                          for d in purchase_orders['order_date']],
        'qty_expected': np.random.randint(50, 500, n_shipments)
    })
    
    # Add actual delivery with some delays
    delay_days = np.zeros(n_shipments)
    delay_mask = np.random.random(n_shipments) < 0.3  # 30% have delays
    delay_days[delay_mask] = np.random.randint(1, 14, delay_mask.sum())
    shipments['delay_days'] = delay_days.astype(int)
    shipments['actual_date'] = [
        exp + timedelta(days=int(delay)) 
        for exp, delay in zip(shipments['expected_date'], shipments['delay_days'])
    ]
    
    # Some quantity discrepancies
    shipments['qty_received'] = shipments['qty_expected'].copy()
    qty_disc_mask = np.random.random(n_shipments) < 0.1
    shipments.loc[qty_disc_mask, 'qty_received'] = (
        shipments.loc[qty_disc_mask, 'qty_expected'] * 
        np.random.uniform(0.9, 0.99, qty_disc_mask.sum())
    ).astype(int)
    
    return shipments


def _generate_promotions(products: pd.DataFrame) -> pd.DataFrame:
    """Generate promotion data"""
    n_promos = DATA_CONFIG['num_promotions']
    promo_types = ['BOGO', 'Percent Off', 'Bundle', 'Clearance', 'Seasonal', 'Flash Sale']
    
    promotions = pd.DataFrame({
        'promo_id': range(1, n_promos + 1),
        'product_id': np.random.randint(1, len(products) + 1, n_promos),
        'promo_type': np.random.choice(promo_types, n_promos),
        'discount_pct': np.random.choice([10, 15, 20, 25, 30, 40, 50], n_promos),
        'start_date': [datetime.now() - timedelta(days=np.random.randint(30, 365)) 
                       for _ in range(n_promos)],
        'duration_days': np.random.choice([7, 14, 21, 30], n_promos),
        'expected_lift_pct': np.random.uniform(30, 80, n_promos)
    })
    
    promotions['end_date'] = [
        s + timedelta(days=int(d)) 
        for s, d in zip(promotions['start_date'], promotions['duration_days'])
    ]
    
    # Actual lift with some variance around expected
    promotions['actual_lift_pct'] = (
        promotions['expected_lift_pct'] * np.random.uniform(0.6, 1.4, n_promos)
    )
    promotions['actual_lift_pct'] = np.round(promotions['actual_lift_pct'], 2)
    promotions['expected_lift_pct'] = np.round(promotions['expected_lift_pct'], 2)
    
    return promotions


def _generate_vendor_sla() -> pd.DataFrame:
    """Generate vendor SLA targets"""
    vendor_sla = pd.DataFrame({
        'supplier_id': range(1, 51),
        'target_on_time_pct': np.random.uniform(85, 98, 50),
        'target_fill_rate_pct': np.random.uniform(90, 99, 50),
        'penalty_per_day_late': np.random.uniform(50, 200, 50)
    })
    vendor_sla['target_on_time_pct'] = np.round(vendor_sla['target_on_time_pct'], 1)
    vendor_sla['target_fill_rate_pct'] = np.round(vendor_sla['target_fill_rate_pct'], 1)
    vendor_sla['penalty_per_day_late'] = np.round(vendor_sla['penalty_per_day_late'], 2)
    return vendor_sla


def _generate_alert_config() -> pd.DataFrame:
    """Generate alert configuration (10 rules)"""
    return pd.DataFrame([
        {'alert_id': 1, 'alert_name': 'Revenue Drop', 'metric': 'revenue_change_pct', 
         'operator': '<', 'threshold_value': -15, 'severity': 'Critical', 
         'channel': 'email,slack', 'enabled': True},
        {'alert_id': 2, 'alert_name': 'Margin Below Target', 'metric': 'margin_pct', 
         'operator': '<', 'threshold_value': 20, 'severity': 'High', 
         'channel': 'email', 'enabled': True},
        {'alert_id': 3, 'alert_name': 'Stockout Risk', 'metric': 'days_to_stockout', 
         'operator': '<', 'threshold_value': 7, 'severity': 'Critical', 
         'channel': 'email,slack,sms', 'enabled': True},
        {'alert_id': 4, 'alert_name': 'Supplier SLA Breach', 'metric': 'on_time_pct', 
         'operator': '<', 'threshold_value': 85, 'severity': 'High', 
         'channel': 'email', 'enabled': True},
        {'alert_id': 5, 'alert_name': 'Invoice Discrepancy', 'metric': 'discrepancy_amount', 
         'operator': '>', 'threshold_value': 500, 'severity': 'Medium', 
         'channel': 'email', 'enabled': True},
        {'alert_id': 6, 'alert_name': 'Dead Stock Alert', 'metric': 'days_no_sale', 
         'operator': '>', 'threshold_value': 90, 'severity': 'Medium', 
         'channel': 'email', 'enabled': True},
        {'alert_id': 7, 'alert_name': 'Price Anomaly', 'metric': 'price_deviation_pct', 
         'operator': '>', 'threshold_value': 10, 'severity': 'High', 
         'channel': 'slack', 'enabled': True},
        {'alert_id': 8, 'alert_name': 'Delivery Delay', 'metric': 'delay_days', 
         'operator': '>', 'threshold_value': 7, 'severity': 'Medium', 
         'channel': 'email', 'enabled': True},
        {'alert_id': 9, 'alert_name': 'DQ Score Low', 'metric': 'dq_score', 
         'operator': '<', 'threshold_value': 90, 'severity': 'High', 
         'channel': 'email,slack', 'enabled': True},
        {'alert_id': 10, 'alert_name': 'High Value at Risk', 'metric': 'value_at_risk', 
         'operator': '>', 'threshold_value': 50000, 'severity': 'Critical', 
         'channel': 'email,slack,sms', 'enabled': True},
    ])

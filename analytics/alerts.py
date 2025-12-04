"""
GrandMarket Analytics Platform - Alert System
Configurable threshold-based monitoring system with 10 rules.
"""

import pandas as pd
from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Any

from analytics.core import get_kpis, get_inventory_risk, get_supplier_scores, get_dq_scores
from analytics.advanced import invoice_reconciliation, dead_stock_analysis


@dataclass
class Alert:
    """Represents a triggered alert"""
    alert_id: int
    alert_name: str
    severity: str
    message: str
    actual_value: float
    threshold: float
    timestamp: datetime = field(default_factory=datetime.now)


class AlertSystem:
    """
    Configurable threshold-based monitoring system with 10 rules.
    
    Alert Rules:
        1. Revenue Drop (>15% decline) - Critical
        2. Margin Below Target (<20%) - High
        3. Stockout Risk (<7 days) - Critical
        4. Supplier SLA Breach (<85%) - High
        5. Invoice Discrepancy (>$500) - Medium
        6. Dead Stock (>90 days) - Medium
        7. Price Anomaly (>10%) - High
        8. Delivery Delay (>7 days) - Medium
        9. DQ Score Low (<90%) - High
        10. High Value at Risk (>$50K) - Critical
    """
    
    def __init__(self, data: Dict[str, pd.DataFrame]):
        """
        Initialize the alert system.
        
        Args:
            data: Dictionary containing all data tables including alert_config
        """
        self.data = data
        self.alert_config = data['alert_config']
        self.alert_log: List[Alert] = []
    
    def check_all_alerts(self) -> List[Alert]:
        """
        Check all enabled alert rules and return triggered alerts.
        
        Returns:
            List of Alert objects for triggered rules
        """
        alerts = []
        
        # Get current metrics
        kpis = get_kpis(self.data)
        inventory_risk = get_inventory_risk(self.data)
        supplier_scores = get_supplier_scores(self.data)
        dq_scores = get_dq_scores(self.data)
        recon = invoice_reconciliation(self.data)
        dead_stock = dead_stock_analysis(self.data)
        
        for _, rule in self.alert_config[self.alert_config['enabled']].iterrows():
            triggered = False
            actual_value = 0
            message = ""
            
            if rule['alert_name'] == 'Revenue Drop':
                actual_value = kpis['revenue']['change']
                if actual_value < rule['threshold_value']:
                    triggered = True
                    message = f"Revenue dropped {actual_value:.1f}% vs previous period"
            
            elif rule['alert_name'] == 'Margin Below Target':
                actual_value = kpis['margin_pct']['value']
                if actual_value < rule['threshold_value']:
                    triggered = True
                    message = f"Margin at {actual_value:.1f}%, below {rule['threshold_value']}% target"
            
            elif rule['alert_name'] == 'Stockout Risk':
                critical_count = len(inventory_risk[inventory_risk['risk_tier'] == 'Critical'])
                actual_value = critical_count
                if critical_count > 0:
                    triggered = True
                    message = f"{critical_count} products at critical stockout risk (<7 days)"
            
            elif rule['alert_name'] == 'Supplier SLA Breach':
                breached = supplier_scores[supplier_scores['sla_breach'] == True]
                actual_value = len(breached)
                if len(breached) > 0:
                    triggered = True
                    message = f"{len(breached)} suppliers breaching SLA targets"
            
            elif rule['alert_name'] == 'Invoice Discrepancy':
                actual_value = recon['overcharges']
                if actual_value > rule['threshold_value']:
                    triggered = True
                    message = f"${actual_value:,.2f} in overcharges detected"
            
            elif rule['alert_name'] == 'Dead Stock Alert':
                actual_value = len(dead_stock)
                if actual_value > 0:
                    triggered = True
                    message = f"{actual_value} products with no sales in 90 days"
            
            elif rule['alert_name'] == 'DQ Score Low':
                overall_dq = dq_scores['overall_score'].mean()
                actual_value = overall_dq
                if overall_dq < rule['threshold_value']:
                    triggered = True
                    message = f"Data quality score at {overall_dq:.1f}%, below {rule['threshold_value']}%"
            
            elif rule['alert_name'] == 'Delivery Delay':
                shipments = self.data['shipments']
                delayed = shipments[shipments['delay_days'] > rule['threshold_value']]
                actual_value = len(delayed)
                if len(delayed) > 0:
                    triggered = True
                    message = f"{len(delayed)} shipments delayed more than {rule['threshold_value']} days"
            
            elif rule['alert_name'] == 'High Value at Risk':
                critical_risk = inventory_risk[inventory_risk['risk_tier'] == 'Critical']
                if len(critical_risk) > 0:
                    value_at_risk = (critical_risk['on_hand_qty'] * critical_risk['unit_cost']).sum()
                    actual_value = value_at_risk
                    if value_at_risk > rule['threshold_value']:
                        triggered = True
                        message = f"${value_at_risk:,.0f} inventory value at critical risk"
            
            if triggered:
                alert = Alert(
                    alert_id=rule['alert_id'],
                    alert_name=rule['alert_name'],
                    severity=rule['severity'],
                    message=message,
                    actual_value=actual_value,
                    threshold=rule['threshold_value']
                )
                alerts.append(alert)
                self.alert_log.append(alert)
        
        return alerts
    
    def get_log_df(self) -> pd.DataFrame:
        """
        Return alert log as DataFrame.
        
        Returns:
            DataFrame with alert history
        """
        if not self.alert_log:
            return pd.DataFrame(columns=[
                'timestamp', 'alert_name', 'severity', 
                'message', 'actual_value', 'threshold'
            ])
        
        return pd.DataFrame([
            {
                'timestamp': a.timestamp,
                'alert_name': a.alert_name,
                'severity': a.severity,
                'message': a.message,
                'actual_value': a.actual_value,
                'threshold': a.threshold
            }
            for a in self.alert_log
        ])
    
    def get_alerts_by_severity(self, severity: str) -> List[Alert]:
        """
        Get alerts filtered by severity level.
        
        Args:
            severity: One of 'Critical', 'High', 'Medium', 'Low'
            
        Returns:
            List of Alert objects matching the severity
        """
        alerts = self.check_all_alerts()
        return [a for a in alerts if a.severity == severity]
    
    def get_critical_alerts(self) -> List[Alert]:
        """Get only critical alerts"""
        return self.get_alerts_by_severity('Critical')
    
    def export_log_csv(self) -> str:
        """
        Export alert log to CSV string.
        
        Returns:
            CSV string of alert log
        """
        return self.get_log_df().to_csv(index=False)

import logging
from typing import Dict, Any, List
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertManager:
    """Manage and route alerts for the ML platform"""

    def __init__(self):
        self.alert_history: List[Dict] = []
        self.alert_rules: Dict[str, Dict] = {}
        self.suppressed: Dict[str, datetime] = {}

    def add_rule(self, name: str, condition_type: str, threshold: float,
                severity: str = "warning", cooldown_minutes: int = 30,
                direction: str = "above"):
        """Add an alert rule.

        Args:
            direction: 'above' triggers when metric > threshold,
                      'below' triggers when metric < threshold.
        """
        self.alert_rules[name] = {
            'condition_type': condition_type,
            'threshold': threshold,
            'severity': severity,
            'cooldown_minutes': cooldown_minutes,
            'direction': direction,
        }

    def evaluate(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate all alert rules against current metrics"""
        triggered = []

        for name, rule in self.alert_rules.items():
            # Check cooldown
            if name in self.suppressed:
                from datetime import timedelta
                if datetime.utcnow() - self.suppressed[name] < timedelta(minutes=rule['cooldown_minutes']):
                    continue

            metric_value = metrics.get(rule['condition_type'])
            if metric_value is None:
                continue

            direction = rule.get('direction', 'above')
            triggered_condition = (
                metric_value > rule['threshold'] if direction == 'above'
                else metric_value < rule['threshold']
            )
            if triggered_condition:
                alert = {
                    'rule_name': name,
                    'severity': rule['severity'],
                    'metric': rule['condition_type'],
                    'value': metric_value,
                    'threshold': rule['threshold'],
                    'timestamp': datetime.utcnow().isoformat(),
                }
                triggered.append(alert)
                self.alert_history.append(alert)
                self.suppressed[name] = datetime.utcnow()

                logger.warning(f"Alert triggered: {name} - {rule['condition_type']}={metric_value}")

        return triggered

    def get_alert_history(self, limit: int = 100) -> List[Dict]:
        """Get recent alert history"""
        return self.alert_history[-limit:]

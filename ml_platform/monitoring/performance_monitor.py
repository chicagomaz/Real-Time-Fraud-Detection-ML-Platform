import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitor model performance in production"""

    def __init__(self, window_size_hours: int = 24, max_predictions: int = 100000):
        self.window_size = timedelta(hours=window_size_hours)
        self.predictions: List[Dict] = []
        self._max_predictions = max_predictions

    def log_prediction(self, transaction_id: str, probability: float,
                      predicted_label: bool, actual_label: Optional[bool] = None,
                      latency_ms: float = 0.0):
        """Log a prediction for monitoring"""
        self.predictions.append({
            'transaction_id': transaction_id,
            'probability': probability,
            'predicted_label': predicted_label,
            'actual_label': actual_label,
            'latency_ms': latency_ms,
            'timestamp': datetime.utcnow(),
        })
        # Evict old predictions to prevent unbounded memory growth
        if len(self.predictions) > self._max_predictions:
            cutoff = datetime.utcnow() - self.window_size
            self.predictions = [p for p in self.predictions if p['timestamp'] >= cutoff]

    def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        cutoff = datetime.utcnow() - self.window_size
        recent = [p for p in self.predictions if p['timestamp'] >= cutoff]

        if not recent:
            return {'status': 'no_data', 'prediction_count': 0}

        labeled = [p for p in recent if p['actual_label'] is not None]
        recent_latencies = [p['latency_ms'] for p in recent]

        metrics = {
            'prediction_count': len(recent),
            'fraud_prediction_rate': sum(1 for p in recent if p['predicted_label']) / len(recent),
            'avg_probability': np.mean([p['probability'] for p in recent]),
            'latency_p50': np.percentile(recent_latencies, 50),
            'latency_p95': np.percentile(recent_latencies, 95),
            'latency_p99': np.percentile(recent_latencies, 99),
        }

        if labeled:
            from sklearn.metrics import roc_auc_score, precision_score, recall_score
            y_true = [p['actual_label'] for p in labeled]
            y_pred = [p['predicted_label'] for p in labeled]
            y_proba = [p['probability'] for p in labeled]

            if len(set(y_true)) > 1:
                metrics['auc_roc'] = roc_auc_score(y_true, y_proba)
                metrics['precision'] = precision_score(y_true, y_pred)
                metrics['recall'] = recall_score(y_true, y_pred)

        return metrics

    def check_alerts(self) -> List[Dict[str, Any]]:
        """Check for alert conditions"""
        metrics = self.get_metrics()
        alerts = []

        if metrics.get('latency_p99', 0) > 100:
            alerts.append({
                'type': 'high_latency',
                'severity': 'warning',
                'message': f"P99 latency {metrics['latency_p99']:.1f}ms exceeds 100ms threshold",
            })

        if metrics.get('fraud_prediction_rate', 0) > 0.1:
            alerts.append({
                'type': 'high_fraud_rate',
                'severity': 'critical',
                'message': f"Fraud prediction rate {metrics['fraud_prediction_rate']:.2%} exceeds 10% threshold",
            })

        if metrics.get('auc_roc', 1.0) < 0.8:
            alerts.append({
                'type': 'model_degradation',
                'severity': 'critical',
                'message': f"AUC-ROC {metrics.get('auc_roc', 0):.4f} below 0.8 threshold",
            })

        return alerts

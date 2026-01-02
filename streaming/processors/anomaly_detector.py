import logging
from typing import Dict, Any, List, Optional
from collections import defaultdict
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Real-time anomaly detection for transaction streams"""

    def __init__(self, z_score_threshold: float = 3.0, min_history: int = 10):
        self.z_score_threshold = z_score_threshold
        self.min_history = min_history
        self.user_stats: Dict[str, Dict] = defaultdict(lambda: {
            'amounts': [],
            'intervals': [],
            'distances': [],
        })

    def check_anomaly(self, transaction: Dict[str, Any], features: Dict[str, Any]) -> Dict[str, Any]:
        """Check if a transaction is anomalous"""
        user_id = transaction['user_id']
        stats = self.user_stats[user_id]

        anomalies = []
        anomaly_scores = {}

        amount_score = self._check_amount_anomaly(transaction['amount'], stats['amounts'])
        if amount_score is not None:
            anomaly_scores['amount'] = amount_score
            if abs(amount_score) > self.z_score_threshold:
                anomalies.append('unusual_amount')

        velocity_score = self._check_velocity_anomaly(features)
        if velocity_score > self.z_score_threshold:
            anomaly_scores['velocity'] = velocity_score
            anomalies.append('high_velocity')

        distance = transaction.get('distance_from_home', 0)
        distance_score = self._check_distance_anomaly(distance, stats['distances'])
        if distance_score is not None and distance_score > self.z_score_threshold:
            anomaly_scores['distance'] = distance_score
            anomalies.append('unusual_location')

        hour = transaction.get('hour_of_day', 12)
        if 1 <= hour <= 5:
            anomaly_scores['time'] = 2.0
            if features.get('user_night_transactions', 0) < 3:
                anomalies.append('unusual_time')

        # Update stats
        stats['amounts'].append(transaction['amount'])
        stats['distances'].append(distance)

        overall_score = np.mean(list(anomaly_scores.values())) if anomaly_scores else 0.0

        return {
            'transaction_id': transaction['transaction_id'],
            'is_anomalous': len(anomalies) > 0,
            'anomaly_types': anomalies,
            'anomaly_scores': anomaly_scores,
            'overall_anomaly_score': float(overall_score),
            'details': self._generate_details(anomalies, anomaly_scores, transaction)
        }

    def _check_amount_anomaly(self, amount: float, history: List[float]) -> Optional[float]:
        """Check if amount is anomalous based on user history"""
        if len(history) < self.min_history:
            return None
        mean = np.mean(history)
        std = np.std(history)
        if std == 0:
            return 0.0
        return (amount - mean) / std

    def _check_velocity_anomaly(self, features: Dict[str, Any]) -> float:
        """Check if transaction velocity is anomalous"""
        txns_last_hour = features.get('transactions_last_hour', 0)
        if txns_last_hour > 5:
            return float(txns_last_hour) / 2.0
        return 0.0

    def _check_distance_anomaly(self, distance: float, history: List[float]) -> Optional[float]:
        """Check if transaction distance is anomalous"""
        if len(history) < self.min_history:
            return None
        mean = np.mean(history)
        std = np.std(history)
        if std == 0:
            return 0.0 if distance <= mean else 3.0
        return (distance - mean) / std

    def _generate_details(self, anomalies: List[str], scores: Dict[str, float],
                         transaction: Dict) -> str:
        """Generate human-readable anomaly details"""
        if not anomalies:
            return "No anomalies detected"

        details = []
        for anomaly in anomalies:
            if anomaly == 'unusual_amount':
                details.append(f"Amount ${transaction['amount']:.2f} is unusual (z-score: {scores.get('amount', 0):.2f})")
            elif anomaly == 'high_velocity':
                details.append(f"High transaction velocity detected (score: {scores.get('velocity', 0):.2f})")
            elif anomaly == 'unusual_location':
                details.append(f"Unusual location (distance z-score: {scores.get('distance', 0):.2f})")
            elif anomaly == 'unusual_time':
                details.append(f"Transaction at unusual hour ({transaction.get('hour_of_day')})")

        return "; ".join(details)

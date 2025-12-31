import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from collections import defaultdict
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


MAX_USER_HISTORY = 1000
MAX_MERCHANT_AMOUNTS = 1000


class FeatureCalculator:
    """Calculate real-time features from transaction streams"""

    def __init__(self):
        self.user_history: Dict[str, List[Dict]] = defaultdict(list)
        self.merchant_stats: Dict[str, Dict] = defaultdict(lambda: {
            'transaction_count': 0,
            'fraud_count': 0,
            'total_amount': 0.0,
            'amounts': []
        })

    def compute_transaction_features(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Compute features for a single transaction"""
        user_id = transaction['user_id']
        merchant_id = transaction['merchant_id']

        user_txns = self.user_history[user_id]
        user_features = self._compute_user_features(user_txns, transaction)
        merchant_features = self._compute_merchant_features(merchant_id)
        txn_features = self._compute_txn_features(transaction, user_txns)

        # Update history (bounded to prevent unbounded memory growth)
        self.user_history[user_id].append(transaction)
        if len(self.user_history[user_id]) > MAX_USER_HISTORY:
            self.user_history[user_id] = self.user_history[user_id][-MAX_USER_HISTORY:]
        stats = self.merchant_stats[merchant_id]
        stats['transaction_count'] += 1
        stats['total_amount'] += transaction['amount']
        stats['amounts'].append(transaction['amount'])
        if len(stats['amounts']) > MAX_MERCHANT_AMOUNTS:
            stats['amounts'] = stats['amounts'][-MAX_MERCHANT_AMOUNTS:]
        if transaction.get('is_fraud'):
            stats['fraud_count'] += 1

        features = {
            'transaction_id': transaction['transaction_id'],
            'user_id': user_id,
            'merchant_id': merchant_id,
            'timestamp': transaction['timestamp'],
            **user_features,
            **merchant_features,
            **txn_features
        }

        return features

    def _compute_user_features(self, history: List[Dict], current: Dict) -> Dict[str, float]:
        """Compute user behavioral features"""
        if not history:
            return {
                'user_avg_amount': current['amount'],
                'user_stddev_amount': 0.0,
                'user_total_transactions': 0,
                'user_category_diversity': 1,
                'user_avg_distance': current.get('distance_from_home', 0),
                'user_weekend_transactions': 0,
                'user_night_transactions': 0,
            }

        amounts = [t['amount'] for t in history]
        categories = set(t.get('merchant_category', '') for t in history)
        distances = [t.get('distance_from_home', 0) for t in history]

        return {
            'user_avg_amount': float(np.mean(amounts)),
            'user_stddev_amount': float(np.std(amounts)) if len(amounts) > 1 else 0.0,
            'user_total_transactions': len(history),
            'user_category_diversity': len(categories),
            'user_avg_distance': float(np.mean(distances)),
            'user_weekend_transactions': sum(1 for t in history if t.get('is_weekend')),
            'user_night_transactions': sum(
                1 for t in history
                if t.get('hour_of_day', 12) in range(22, 24) or t.get('hour_of_day', 12) in range(0, 6)
            ),
        }

    def _compute_merchant_features(self, merchant_id: str) -> Dict[str, float]:
        """Compute merchant risk features"""
        stats = self.merchant_stats[merchant_id]
        txn_count = stats['transaction_count']

        if txn_count == 0:
            return {
                'merchant_fraud_rate': 0.0,
                'merchant_transaction_count': 0,
                'merchant_amount_stddev': 0.0,
            }

        return {
            'merchant_fraud_rate': stats['fraud_count'] / txn_count,
            'merchant_transaction_count': txn_count,
            'merchant_amount_stddev': float(np.std(stats['amounts'])) if len(stats['amounts']) > 1 else 0.0,
        }

    def _compute_txn_features(self, transaction: Dict, history: List[Dict]) -> Dict[str, float]:
        """Compute transaction-specific features"""
        features = {
            'amount': transaction['amount'],
            'distance_from_home': transaction.get('distance_from_home', 0),
            'days_since_last_transaction': transaction.get('days_since_last_transaction', 0),
            'hour_of_day': transaction.get('hour_of_day', 0),
            'is_weekend': float(transaction.get('is_weekend', False)),
        }

        if history:
            last_txn = history[-1]
            features['time_since_last'] = (
                datetime.fromisoformat(transaction['timestamp']) -
                datetime.fromisoformat(last_txn['timestamp'])
            ).total_seconds()

            if last_txn['amount'] > 0:
                features['amount_change_ratio'] = (
                    (transaction['amount'] - last_txn['amount']) / last_txn['amount']
                )
            else:
                features['amount_change_ratio'] = 0.0

            now = datetime.fromisoformat(transaction['timestamp'])
            one_hour_ago = now - timedelta(hours=1)
            one_day_ago = now - timedelta(days=1)

            features['transactions_last_hour'] = sum(
                1 for t in history
                if datetime.fromisoformat(t['timestamp']) >= one_hour_ago
            )
            features['transactions_last_day'] = sum(
                1 for t in history
                if datetime.fromisoformat(t['timestamp']) >= one_day_ago
            )
        else:
            features['time_since_last'] = 0.0
            features['amount_change_ratio'] = 0.0
            features['transactions_last_hour'] = 0
            features['transactions_last_day'] = 0

        return features

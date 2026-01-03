import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from collections import defaultdict
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WindowedAggregator:
    """Compute windowed aggregations over transaction streams"""

    def __init__(self, window_size_minutes: int = 5, slide_interval_minutes: int = 1):
        self.window_size = timedelta(minutes=window_size_minutes)
        self.slide_interval = timedelta(minutes=slide_interval_minutes)
        self.windows: Dict[str, List[Dict]] = defaultdict(list)
        self.last_cleanup = datetime.utcnow()

    def add_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Add a transaction and compute window aggregations"""
        user_id = transaction['user_id']
        self.windows[user_id].append(transaction)

        now = datetime.utcnow()
        if (now - self.last_cleanup).total_seconds() > 60:
            self._cleanup_expired_windows()
            self.last_cleanup = now

        return self.compute_window_features(user_id)

    def compute_window_features(self, user_id: str) -> Dict[str, Any]:
        """Compute features for the current window"""
        now = datetime.utcnow()
        window_start = now - self.window_size

        window_txns = [
            t for t in self.windows[user_id]
            if datetime.fromisoformat(t['timestamp']) >= window_start
        ]

        if not window_txns:
            return self._empty_window_features(user_id)

        amounts = [t['amount'] for t in window_txns]

        return {
            'user_id': user_id,
            'window_start': window_start.isoformat(),
            'window_end': now.isoformat(),
            'transaction_count': len(window_txns),
            'total_amount': sum(amounts),
            'avg_amount': float(np.mean(amounts)),
            'stddev_amount': float(np.std(amounts)) if len(amounts) > 1 else 0.0,
            'max_amount': max(amounts),
            'min_amount': min(amounts),
            'unique_categories': len(set(t.get('merchant_category', '') for t in window_txns)),
            'unique_merchants': len(set(t.get('merchant_id', '') for t in window_txns)),
            'weekend_transactions': sum(1 for t in window_txns if t.get('is_weekend')),
            'remote_transactions': sum(
                1 for t in window_txns if t.get('distance_from_home', 0) > 500
            ),
            'avg_distance_from_home': float(np.mean([
                t.get('distance_from_home', 0) for t in window_txns
            ])),
            'max_distance_from_home': max(
                t.get('distance_from_home', 0) for t in window_txns
            ),
            'median_amount': float(np.median(amounts)),
            'p95_amount': float(np.percentile(amounts, 95)) if len(amounts) > 1 else amounts[0],
        }

    def _empty_window_features(self, user_id: str) -> Dict[str, Any]:
        """Return empty features for a window with no transactions"""
        now = datetime.utcnow()
        return {
            'user_id': user_id,
            'window_start': (now - self.window_size).isoformat(),
            'window_end': now.isoformat(),
            'transaction_count': 0,
            'total_amount': 0.0,
            'avg_amount': 0.0,
            'stddev_amount': 0.0,
            'max_amount': 0.0,
            'min_amount': 0.0,
            'unique_categories': 0,
            'unique_merchants': 0,
            'weekend_transactions': 0,
            'remote_transactions': 0,
            'avg_distance_from_home': 0.0,
            'max_distance_from_home': 0.0,
            'median_amount': 0.0,
            'p95_amount': 0.0,
        }

    def _cleanup_expired_windows(self):
        """Remove expired transactions from windows"""
        cutoff = datetime.utcnow() - self.window_size * 2
        for user_id in list(self.windows.keys()):
            self.windows[user_id] = [
                t for t in self.windows[user_id]
                if datetime.fromisoformat(t['timestamp']) >= cutoff
            ]
            if not self.windows[user_id]:
                del self.windows[user_id]

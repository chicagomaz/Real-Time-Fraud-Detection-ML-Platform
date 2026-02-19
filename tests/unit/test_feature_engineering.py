import pytest
import numpy as np
from streaming.processors.feature_calculator import FeatureCalculator
from streaming.processors.anomaly_detector import AnomalyDetector


class TestFeatureCalculator:
    def setup_method(self):
        self.calculator = FeatureCalculator()

    def test_compute_first_transaction(self):
        txn = {
            'transaction_id': 'txn_1',
            'user_id': 'user_1',
            'merchant_id': 'merchant_1',
            'amount': 100.0,
            'merchant_category': 'grocery',
            'timestamp': '2024-01-15T10:00:00',
            'distance_from_home': 5.0,
            'is_weekend': False,
            'hour_of_day': 10,
        }

        features = self.calculator.compute_transaction_features(txn)

        assert features['transaction_id'] == 'txn_1'
        assert features['amount'] == 100.0
        assert features['user_total_transactions'] == 0
        assert features['merchant_transaction_count'] == 0

    def test_compute_subsequent_transaction(self):
        txn1 = {
            'transaction_id': 'txn_1', 'user_id': 'user_1',
            'merchant_id': 'merchant_1', 'amount': 100.0,
            'merchant_category': 'grocery', 'timestamp': '2024-01-15T10:00:00',
            'distance_from_home': 5.0, 'is_weekend': False, 'hour_of_day': 10,
        }
        txn2 = {
            'transaction_id': 'txn_2', 'user_id': 'user_1',
            'merchant_id': 'merchant_2', 'amount': 200.0,
            'merchant_category': 'retail', 'timestamp': '2024-01-15T11:00:00',
            'distance_from_home': 15.0, 'is_weekend': False, 'hour_of_day': 11,
        }

        self.calculator.compute_transaction_features(txn1)
        features = self.calculator.compute_transaction_features(txn2)

        assert features['user_total_transactions'] == 1
        assert features['user_avg_amount'] == 100.0


class TestAnomalyDetector:
    def setup_method(self):
        self.detector = AnomalyDetector(z_score_threshold=3.0, min_history=5)

    def test_no_anomaly_insufficient_history(self):
        txn = {
            'transaction_id': 'txn_1', 'user_id': 'user_1',
            'amount': 100.0, 'distance_from_home': 5.0, 'hour_of_day': 10,
        }
        features = {'transactions_last_hour': 1, 'user_night_transactions': 0}

        result = self.detector.check_anomaly(txn, features)

        assert not result['is_anomalous']

    def test_high_velocity_anomaly(self):
        txn = {
            'transaction_id': 'txn_1', 'user_id': 'user_1',
            'amount': 100.0, 'distance_from_home': 5.0, 'hour_of_day': 10,
        }
        features = {'transactions_last_hour': 10, 'user_night_transactions': 0}

        result = self.detector.check_anomaly(txn, features)

        assert 'high_velocity' in result['anomaly_types']

import pytest
import numpy as np
from streaming.producers.transaction_generator import TransactionGenerator


class TestDataQuality:
    def setup_method(self):
        self.generator = TransactionGenerator(fraud_rate=0.02)

    def test_transaction_has_required_fields(self):
        txn = self.generator.generate_transaction()

        required_fields = [
            'transaction_id', 'user_id', 'merchant_id', 'amount',
            'merchant_category', 'timestamp', 'is_fraud'
        ]

        for field in required_fields:
            assert field in txn, f"Missing field: {field}"

    def test_amount_is_positive(self):
        for _ in range(100):
            txn = self.generator.generate_transaction()
            assert txn['amount'] > 0, "Amount should be positive"

    def test_fraud_rate_approximately_correct(self):
        fraud_count = 0
        total = 10000

        for _ in range(total):
            txn = self.generator.generate_transaction()
            if txn['is_fraud']:
                fraud_count += 1

        actual_rate = fraud_count / total
        assert 0.01 <= actual_rate <= 0.04, f"Fraud rate {actual_rate} outside expected range"

    def test_user_id_is_uuid(self):
        txn = self.generator.generate_transaction()
        assert len(txn['user_id']) == 36  # UUID format

    def test_merchant_categories_valid(self):
        valid_categories = ['grocery', 'gas', 'restaurant', 'retail', 'online', 'travel', 'entertainment']

        for _ in range(100):
            txn = self.generator.generate_transaction()
            assert txn['merchant_category'] in valid_categories

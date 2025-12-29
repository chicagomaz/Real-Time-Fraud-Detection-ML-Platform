import json
import random
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any
import numpy as np
from faker import Faker


class TransactionGenerator:
    """Generate realistic fraud detection transaction data"""

    def __init__(self, fraud_rate: float = 0.02):
        self.faker = Faker()
        self.fraud_rate = fraud_rate
        self.users = self._generate_users(1000)
        self.merchants = self._generate_merchants(500)

    def _generate_users(self, count: int) -> list:
        """Generate synthetic user profiles"""
        users = []
        for _ in range(count):
            users.append({
                'user_id': str(uuid.uuid4()),
                'age': random.randint(18, 80),
                'account_age_days': random.randint(1, 3650),
                'credit_score': random.randint(300, 850),
                'avg_monthly_spending': random.uniform(500, 10000),
                'location': self.faker.city(),
                'device_id': str(uuid.uuid4())
            })
        return users

    def _generate_merchants(self, count: int) -> list:
        """Generate synthetic merchant profiles"""
        categories = ['grocery', 'gas', 'restaurant', 'retail', 'online', 'travel', 'entertainment']
        merchants = []
        for _ in range(count):
            merchants.append({
                'merchant_id': str(uuid.uuid4()),
                'name': self.faker.company(),
                'category': random.choice(categories),
                'risk_score': random.uniform(0, 1),
                'location': self.faker.city()
            })
        return merchants

    def generate_transaction(self) -> Dict[str, Any]:
        """Generate a single transaction with fraud patterns"""
        user = random.choice(self.users)
        merchant = random.choice(self.merchants)

        is_fraud = random.random() < self.fraud_rate

        if not is_fraud:
            amount = np.random.lognormal(3.5, 1.5)
            amount = min(amount, user['avg_monthly_spending'] * 0.3)
        else:
            fraud_pattern = random.choice(['high_amount', 'velocity', 'unusual_merchant'])
            if fraud_pattern == 'high_amount':
                amount = user['avg_monthly_spending'] * random.uniform(0.5, 2.0)
            elif fraud_pattern == 'velocity':
                amount = random.uniform(50, 500)
            else:
                amount = random.uniform(100, 1000)

        transaction = {
            'transaction_id': str(uuid.uuid4()),
            'user_id': user['user_id'],
            'merchant_id': merchant['merchant_id'],
            'amount': round(amount, 2),
            'merchant_category': merchant['category'],
            'timestamp': datetime.utcnow().isoformat(),
            'location': merchant['location'],
            'user_location': user['location'],
            'distance_from_home': random.uniform(0, 500) if not is_fraud else random.uniform(100, 2000),
            'days_since_last_transaction': random.randint(0, 30),
            'is_weekend': datetime.utcnow().weekday() >= 5,
            'hour_of_day': datetime.utcnow().hour,
            'device_id': user['device_id'],
            'is_fraud': is_fraud
        }

        return transaction

    def generate_stream(self, events_per_second: int = 10):
        """Generate continuous stream of transactions"""
        while True:
            for _ in range(events_per_second):
                transaction = self.generate_transaction()
                yield transaction
            time.sleep(1)


if __name__ == "__main__":
    generator = TransactionGenerator(fraud_rate=0.02)
    for transaction in generator.generate_stream(events_per_second=10):
        print(json.dumps(transaction))

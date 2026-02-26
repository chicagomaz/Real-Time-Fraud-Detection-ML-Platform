import json
import random
import uuid
from datetime import datetime
from typing import Dict, Any, List
from faker import Faker


class MerchantGenerator:
    """Generate merchant profile and risk data"""

    def __init__(self):
        self.faker = Faker()
        self.categories = [
            'grocery', 'gas', 'restaurant', 'retail', 'online',
            'travel', 'entertainment', 'healthcare', 'education'
        ]
        self.risk_tiers = ['low', 'medium', 'high', 'critical']

    def generate_merchant(self) -> Dict[str, Any]:
        """Generate a merchant profile"""
        category = random.choice(self.categories)
        risk_score = random.uniform(0, 1)

        merchant = {
            'merchant_id': str(uuid.uuid4()),
            'name': self.faker.company(),
            'category': category,
            'sub_category': f"{category}_{random.randint(1, 5)}",
            'location': {
                'city': self.faker.city(),
                'state': self.faker.state(),
                'country': self.faker.country_code(),
                'latitude': float(self.faker.latitude()),
                'longitude': float(self.faker.longitude())
            },
            'risk_score': round(risk_score, 4),
            'risk_tier': self._score_to_tier(risk_score),
            'registration_date': self.faker.date_between(
                start_date='-5y', end_date='today'
            ).isoformat(),
            'is_online': random.random() < 0.3,
            'avg_transaction_amount': round(random.uniform(10, 500), 2),
            'monthly_volume': random.randint(100, 100000),
            'chargeback_rate': round(random.uniform(0, 0.05), 4),
            'created_at': datetime.utcnow().isoformat()
        }

        return merchant

    def _score_to_tier(self, score: float) -> str:
        """Convert risk score to tier"""
        if score < 0.25:
            return 'low'
        elif score < 0.5:
            return 'medium'
        elif score < 0.75:
            return 'high'
        return 'critical'

    def generate_batch(self, count: int = 100) -> List[Dict[str, Any]]:
        """Generate a batch of merchant profiles"""
        return [self.generate_merchant() for _ in range(count)]


if __name__ == "__main__":
    generator = MerchantGenerator()
    merchants = generator.generate_batch(10)
    for merchant in merchants:
        print(json.dumps(merchant, default=str))

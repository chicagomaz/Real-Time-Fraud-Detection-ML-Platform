import json
import random
import uuid
from datetime import datetime
from typing import Dict, Any
from faker import Faker


class UserEventGenerator:
    """Generate user behavioral events for feature enrichment"""

    def __init__(self):
        self.faker = Faker()
        self.event_types = [
            'login', 'logout', 'password_change', 'profile_update',
            'device_change', 'address_change', 'card_added', 'card_removed'
        ]

    def generate_event(self, user_id: str) -> Dict[str, Any]:
        """Generate a single user event"""
        event_type = random.choice(self.event_types)

        event = {
            'event_id': str(uuid.uuid4()),
            'user_id': user_id,
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat(),
            'ip_address': self.faker.ipv4(),
            'user_agent': self.faker.user_agent(),
            'device_fingerprint': str(uuid.uuid4()),
            'session_id': str(uuid.uuid4()),
            'metadata': self._generate_event_metadata(event_type)
        }

        return event

    def _generate_event_metadata(self, event_type: str) -> Dict[str, Any]:
        """Generate event-specific metadata"""
        metadata = {}

        if event_type == 'login':
            metadata = {
                'method': random.choice(['password', 'biometric', 'sso']),
                'success': random.random() > 0.05,
                'attempts': random.randint(1, 5)
            }
        elif event_type == 'password_change':
            metadata = {
                'forced': random.random() < 0.1,
                'strength_score': random.randint(1, 10)
            }
        elif event_type == 'device_change':
            metadata = {
                'new_device_type': random.choice(['mobile', 'desktop', 'tablet']),
                'os': random.choice(['iOS', 'Android', 'Windows', 'macOS'])
            }
        elif event_type == 'address_change':
            metadata = {
                'country_changed': random.random() < 0.1,
                'state_changed': random.random() < 0.3
            }

        return metadata


if __name__ == "__main__":
    generator = UserEventGenerator()
    for _ in range(10):
        event = generator.generate_event(str(uuid.uuid4()))
        print(json.dumps(event))

import random
import uuid
from datetime import datetime
from locust import HttpUser, task, between


class FraudDetectionUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(10)
    def predict_transaction(self):
        payload = {
            "transaction_id": str(uuid.uuid4()),
            "user_id": f"user_{random.randint(1, 1000)}",
            "merchant_id": f"merchant_{random.randint(1, 500)}",
            "amount": round(random.uniform(1, 5000), 2),
            "merchant_category": random.choice(
                ["grocery", "gas", "restaurant", "retail", "online"]
            ),
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.client.post("/predict", json=payload)

    @task(1)
    def health_check(self):
        self.client.get("/health")

    @task(1)
    def feature_importance(self):
        self.client.get("/feature_importance")

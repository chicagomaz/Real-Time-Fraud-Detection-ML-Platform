import pytest
import httpx
import json
from datetime import datetime
import numpy as np

BASE_URL = "http://localhost:8000"


@pytest.fixture
def client():
    return httpx.AsyncClient(base_url=BASE_URL)


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert "model_loaded" in data


@pytest.mark.asyncio
async def test_single_prediction(client):
    request_data = {
        "transaction_id": "test_123",
        "user_id": "user_456",
        "merchant_id": "merchant_789",
        "amount": 150.00,
        "merchant_category": "grocery",
        "timestamp": datetime.utcnow().isoformat(),
        "location": "New York",
        "device_id": "device_123"
    }

    response = await client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert data["transaction_id"] == "test_123"
    assert 0 <= data["fraud_probability"] <= 1
    assert isinstance(data["is_fraud"], bool)
    assert data["risk_level"] in ["low", "medium", "high"]
    assert data["processing_time_ms"] > 0


@pytest.mark.asyncio
async def test_batch_prediction(client):
    requests = [
        {
            "transaction_id": f"test_{i}",
            "user_id": f"user_{i}",
            "merchant_id": f"merchant_{i}",
            "amount": float(np.random.uniform(10, 1000)),
            "merchant_category": "grocery",
            "timestamp": datetime.utcnow().isoformat()
        }
        for i in range(10)
    ]

    response = await client.post("/batch_predict", json=requests)
    assert response.status_code == 200
    data = response.json()
    assert data["batch_size"] == 10


@pytest.mark.asyncio
async def test_feature_importance(client):
    response = await client.get("/feature_importance")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert len(data) > 0

# API Documentation

## Base URL
- Local: `http://localhost:8000`
- Production: `https://api.fraud-detection.example.com`

## Endpoints

### POST /predict
Predict fraud probability for a single transaction.

**Request Body:**
```json
{
  "transaction_id": "txn_123",
  "user_id": "user_456",
  "merchant_id": "merchant_789",
  "amount": 150.00,
  "merchant_category": "grocery"
}
```

**Response:**
```json
{
  "transaction_id": "txn_123",
  "fraud_probability": 0.05,
  "is_fraud": false,
  "risk_level": "low",
  "confidence": 0.9,
  "processing_time_ms": 12.5
}
```

### GET /health
Check system health status.

### GET /metrics
Prometheus metrics endpoint.

### GET /feature_importance
Get model feature importance scores.

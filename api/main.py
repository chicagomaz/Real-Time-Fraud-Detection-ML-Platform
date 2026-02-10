from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import numpy as np
import joblib
import os
import redis
import json
import logging
from datetime import datetime, timedelta, timezone
import uvicorn
from prometheus_client import Counter, Histogram, generate_latest
import time
from api.utils.authentication import verify_api_key

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

model = None
scaler = None
redis_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Modern lifespan handler for startup/shutdown events."""
    global model, scaler, redis_client
    try:
        model = joblib.load(os.getenv("MODEL_PATH", "models") + "/model.pkl")
        scaler = joblib.load(os.getenv("MODEL_PATH", "models") + "/scaler.pkl")
        logger.info("Model loaded successfully")
        redis_client = FeatureStoreClient(
            redis_host=os.getenv("REDIS_HOST", "localhost"),
            redis_port=int(os.getenv("REDIS_PORT", "6379"))
        )
        logger.info("Feature store client initialized")
    except Exception as e:
        logger.warning(f"Initialization incomplete (demo mode): {e}")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Fraud Detection API",
    description="Real-time fraud detection inference API",
    version="1.0.0",
    lifespan=lifespan
)

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

prediction_counter = Counter('fraud_predictions_total',
                            'Total number of predictions',
                            ['prediction'])
prediction_latency = Histogram('fraud_prediction_duration_seconds',
                              'Prediction latency')
feature_fetch_latency = Histogram('feature_fetch_duration_seconds',
                                 'Feature fetching latency')

class TransactionRequest(BaseModel):
    transaction_id: str = Field(..., description="Unique transaction ID")
    user_id: str = Field(..., description="User ID")
    merchant_id: str = Field(..., description="Merchant ID")
    amount: float = Field(..., gt=0, description="Transaction amount")
    merchant_category: str = Field(..., description="Merchant category")
    timestamp: Optional[str] = Field(None, description="Transaction timestamp")
    location: Optional[str] = Field(None, description="Transaction location")
    device_id: Optional[str] = Field(None, description="Device ID")

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "transaction_id": "txn_123456",
                "user_id": "user_789",
                "merchant_id": "merchant_456",
                "amount": 150.00,
                "merchant_category": "grocery",
                "timestamp": "2024-01-15T10:30:00Z",
                "location": "New York",
                "device_id": "device_123"
            }]
        }
    }


class PredictionResponse(BaseModel):
    transaction_id: str
    fraud_probability: float
    is_fraud: bool
    risk_level: str
    confidence: float
    explanation: Optional[Dict[str, Any]] = None
    processing_time_ms: float


class FeatureStoreClient:
    """Client for fetching features from online and offline stores"""

    def __init__(self, redis_host: str = "localhost", redis_port: int = 6379):
        self.redis_client = redis.Redis(
            host=redis_host, port=redis_port, decode_responses=True
        )

    async def get_user_features(self, user_id: str) -> Dict[str, Any]:
        cache_key = f"user_features:{user_id}"
        cached = self.redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Default feature values for demo - in production, these would come from the offline feature store
        features = {
            "user_avg_amount": 250.0,
            "user_stddev_amount": 50.0,
            "user_total_transactions": 100,
            "user_category_diversity": 5,
            "user_avg_distance": 25.0,
            "user_weekend_transactions": 20,
            "user_night_transactions": 10,
            "transactions_last_hour": 1,
            "transactions_last_day": 5,
        }

        self.redis_client.setex(cache_key, 3600, json.dumps(features))
        return features

    async def get_merchant_features(self, merchant_id: str) -> Dict[str, Any]:
        cache_key = f"merchant_features:{merchant_id}"
        cached = self.redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # Default feature values for demo - in production, these would come from the offline feature store
        features = {
            "merchant_fraud_rate": 0.02,
            "merchant_transaction_count": 1000,
            "merchant_amount_stddev": 75.0,
        }

        self.redis_client.setex(cache_key, 3600, json.dumps(features))
        return features



@app.get("/")
async def root():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/health")
async def health():
    health_status = {
        "status": "healthy",
        "model_loaded": model is not None,
        "redis_connected": redis_client is not None,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    try:
        if redis_client is not None:
            redis_client.redis_client.ping()
            health_status["redis_status"] = "connected"
        else:
            health_status["redis_status"] = "not initialized"
            health_status["status"] = "degraded"
    except Exception:
        health_status["redis_status"] = "disconnected"
        health_status["status"] = "degraded"
    return health_status


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: TransactionRequest, background_tasks: BackgroundTasks, api_key_info: dict = Depends(verify_api_key)):
    start_time = time.time()

    if model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    if redis_client is None:
        raise HTTPException(status_code=503, detail="Feature store not available")

    try:
        with feature_fetch_latency.time():
            user_features = await redis_client.get_user_features(request.user_id)
            merchant_features = await redis_client.get_merchant_features(request.merchant_id)

        ts = datetime.fromisoformat(request.timestamp) if request.timestamp else datetime.now(timezone.utc)

        # Default feature values for demo - in production, distance/time features
        # would be computed from the user's transaction history in the feature store
        features = {
            "amount": request.amount,
            "distance_from_home": 10.0,
            "days_since_last_transaction": 1,
            "hour_of_day": ts.hour,
            "is_weekend": ts.weekday() >= 5,
            **user_features,
            **merchant_features,
            "time_since_last": 3600.0,
            "amount_change_ratio": 0.0,
        }

        feature_array = np.array([[
            features["amount"], features["distance_from_home"],
            features["days_since_last_transaction"], features["hour_of_day"],
            float(features["is_weekend"]), features["user_avg_amount"],
            features["user_stddev_amount"], features["user_total_transactions"],
            features["user_category_diversity"], features["user_avg_distance"],
            features["user_weekend_transactions"], features["user_night_transactions"],
            features["merchant_fraud_rate"], features["merchant_transaction_count"],
            features["merchant_amount_stddev"], features["transactions_last_hour"],
            features["transactions_last_day"], features["time_since_last"],
            features["amount_change_ratio"]
        ]])

        feature_array_scaled = scaler.transform(feature_array)

        with prediction_latency.time():
            fraud_probability = model.predict_proba(feature_array_scaled)[0, 1]
            is_fraud = fraud_probability > 0.5

        if fraud_probability < 0.3:
            risk_level = "low"
        elif fraud_probability < 0.7:
            risk_level = "medium"
        else:
            risk_level = "high"

        confidence = abs(fraud_probability - 0.5) * 2

        explanation = {
            "top_risk_factors": [
                f for f in [
                    {"factor": "unusual_amount", "impact": 0.3} if features["amount"] > features["user_avg_amount"] * 2 else None,
                    {"factor": "high_velocity", "impact": 0.2} if features["transactions_last_hour"] > 3 else None,
                    {"factor": "risky_merchant", "impact": 0.25} if features["merchant_fraud_rate"] > 0.05 else None,
                ] if f is not None
            ],
            "feature_values": {
                "amount_vs_average": features["amount"] / max(features["user_avg_amount"], 0.01),
                "recent_transactions": features["transactions_last_hour"],
                "merchant_risk": features["merchant_fraud_rate"]
            }
        }

        prediction_counter.labels(prediction=str(is_fraud)).inc()
        processing_time_ms = (time.time() - start_time) * 1000

        background_tasks.add_task(log_prediction, request.transaction_id, fraud_probability, is_fraud)

        return PredictionResponse(
            transaction_id=request.transaction_id,
            fraud_probability=float(fraud_probability),
            is_fraud=bool(is_fraud),
            risk_level=risk_level,
            confidence=float(confidence),
            explanation=explanation,
            processing_time_ms=processing_time_ms
        )
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


MAX_BATCH_SIZE = 100


@app.post("/batch_predict")
async def batch_predict(
    requests: List[TransactionRequest],
    background_tasks: BackgroundTasks,
    api_key_info: dict = Depends(verify_api_key),
):
    if len(requests) > MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Batch size exceeds maximum of {MAX_BATCH_SIZE}",
        )
    predictions = []
    for req in requests:
        pred = await predict(req, background_tasks, api_key_info)
        predictions.append(pred)
    return {"predictions": predictions, "batch_size": len(requests)}


@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain; version=0.0.4")


@app.get("/feature_importance")
async def feature_importance():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    importance = model.feature_importances_
    feature_names = [
        "amount", "distance_from_home", "days_since_last_transaction",
        "hour_of_day", "is_weekend", "user_avg_amount", "user_stddev_amount",
        "user_total_transactions", "user_category_diversity", "user_avg_distance",
        "user_weekend_transactions", "user_night_transactions",
        "merchant_fraud_rate", "merchant_transaction_count", "merchant_amount_stddev",
        "transactions_last_hour", "transactions_last_day", "time_since_last",
        "amount_change_ratio"
    ]

    importance_dict = dict(zip(feature_names, [float(x) for x in importance]))
    return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))


async def log_prediction(transaction_id: str, probability: float, prediction: bool):
    log_entry = {
        "transaction_id": transaction_id,
        "probability": probability,
        "prediction": prediction,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    logger.info(f"Prediction logged: {log_entry}")


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, log_level="info")

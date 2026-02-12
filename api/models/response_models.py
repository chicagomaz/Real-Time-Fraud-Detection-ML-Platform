from pydantic import BaseModel
from typing import Dict, Any, Optional, List


class PredictionResponse(BaseModel):
    transaction_id: str
    fraud_probability: float
    is_fraud: bool
    risk_level: str
    confidence: float
    explanation: Optional[Dict[str, Any]] = None
    processing_time_ms: float


class BatchPredictionResponse(BaseModel):
    predictions: List[PredictionResponse]
    batch_size: int
    total_processing_time_ms: float


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    redis_connected: bool
    timestamp: str

from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from api.models.request_models import TransactionRequest
from api.models.response_models import PredictionResponse

router = APIRouter(prefix="/v1", tags=["inference"])


@router.post("/predict", response_model=PredictionResponse)
async def predict_v1(request: TransactionRequest):
    """V1 prediction endpoint"""
    # Delegates to main predict logic
    from api.main import predict
    from fastapi import BackgroundTasks
    return await predict(request, BackgroundTasks())

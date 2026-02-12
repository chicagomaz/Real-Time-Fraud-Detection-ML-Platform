from fastapi import APIRouter
from typing import Dict, Any
from datetime import datetime

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/status")
async def system_status():
    """Get system status"""
    return {
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "api": "healthy",
            "model": "loaded",
            "feature_store": "connected",
        }
    }


@router.get("/predictions/summary")
async def prediction_summary():
    """Get prediction summary"""
    return {
        "total_predictions": 0,
        "fraud_rate": 0.0,
        "avg_latency_ms": 0.0,
        "period": "last_24h",
    }

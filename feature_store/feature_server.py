import logging
import os
from contextlib import asynccontextmanager
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

from feature_store.online_store import RedisOnlineStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

online_store: Optional[RedisOnlineStore] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global online_store
    try:
        online_store = RedisOnlineStore(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
        )
        logger.info("Feature server started")
    except Exception as e:
        logger.warning(f"Redis not available: {e}")
    yield
    logger.info("Feature server shutting down")


app = FastAPI(title="Feature Server", version="1.0.0", lifespan=lifespan)


class FeatureRequest(BaseModel):
    entity_type: str
    entity_id: str
    features: List[str] = []


class BatchFeatureRequest(BaseModel):
    entity_type: str
    entity_ids: List[str]
    features: List[str] = []


@app.get("/health")
async def health():
    redis_healthy = online_store.health_check() if online_store else False
    return {
        "status": "healthy" if redis_healthy else "degraded",
        "redis": redis_healthy,
    }


@app.post("/features")
async def get_features(request: FeatureRequest) -> Dict[str, Any]:
    """Get features for a single entity"""
    if online_store is None:
        raise HTTPException(status_code=503, detail="Feature store not available")
    features = online_store.get_features(request.entity_type, request.entity_id)

    if not features:
        raise HTTPException(status_code=404, detail="Features not found")

    if request.features:
        features = {k: v for k, v in features.items() if k in request.features}

    return {"entity_id": request.entity_id, "features": features}


@app.post("/batch_features")
async def get_batch_features(request: BatchFeatureRequest) -> Dict[str, Any]:
    """Get features for multiple entities"""
    if online_store is None:
        raise HTTPException(status_code=503, detail="Feature store not available")
    features = online_store.get_batch_features(request.entity_type, request.entity_ids)
    return {"features": features}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)

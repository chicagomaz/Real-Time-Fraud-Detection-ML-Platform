from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List

router = APIRouter(prefix="/features", tags=["features"])


@router.get("/{entity_type}/{entity_id}")
async def get_features(entity_type: str, entity_id: str):
    """Get features for an entity"""
    from api.main import redis_client

    if entity_type == "user":
        features = await redis_client.get_user_features(entity_id)
    elif entity_type == "merchant":
        features = await redis_client.get_merchant_features(entity_id)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown entity type: {entity_type}")

    return {"entity_type": entity_type, "entity_id": entity_id, "features": features}

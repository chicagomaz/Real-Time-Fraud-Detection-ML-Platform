import json
import logging
import os
from typing import Optional
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

logger = logging.getLogger(__name__)

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def _load_api_keys():
    """Load API keys from environment variable. Keys should be a JSON object."""
    keys_json = os.getenv("API_KEYS", '{}')
    try:
        return json.loads(keys_json)
    except json.JSONDecodeError:
        logger.error("Failed to parse API_KEYS environment variable as JSON")
        return {}


VALID_API_KEYS = _load_api_keys()


async def verify_api_key(api_key: Optional[str] = Security(API_KEY_HEADER)):
    """Verify API key for authentication"""
    if api_key is None:
        raise HTTPException(status_code=401, detail="API key required")

    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API key")

    return VALID_API_KEYS[api_key]

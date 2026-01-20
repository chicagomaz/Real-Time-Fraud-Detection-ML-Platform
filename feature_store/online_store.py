import json
import logging
from typing import Dict, Any, Optional, List
import redis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RedisOnlineStore:
    """Online feature store backed by Redis for low-latency serving"""

    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)

    def get_features(self, entity_type: str, entity_id: str) -> Dict[str, Any]:
        """Get features for an entity from the online store"""
        key = f"features:{entity_type}:{entity_id}"

        cached = self.client.get(key)
        if cached:
            return json.loads(cached)

        return {}

    def set_features(self, entity_type: str, entity_id: str,
                    features: Dict[str, Any], ttl: int = 3600):
        """Set features for an entity in the online store"""
        key = f"features:{entity_type}:{entity_id}"
        self.client.setex(key, ttl, json.dumps(features, default=str))

    def get_batch_features(self, entity_type: str, entity_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """Get features for multiple entities"""
        pipe = self.client.pipeline()

        for entity_id in entity_ids:
            key = f"features:{entity_type}:{entity_id}"
            pipe.get(key)

        results = pipe.execute()

        features = {}
        for entity_id, result in zip(entity_ids, results):
            if result:
                features[entity_id] = json.loads(result)
            else:
                features[entity_id] = {}

        return features

    def set_batch_features(self, entity_type: str,
                          features_map: Dict[str, Dict[str, Any]], ttl: int = 3600):
        """Set features for multiple entities"""
        pipe = self.client.pipeline()

        for entity_id, features in features_map.items():
            key = f"features:{entity_type}:{entity_id}"
            pipe.setex(key, ttl, json.dumps(features, default=str))

        pipe.execute()
        logger.info(f"Set features for {len(features_map)} {entity_type} entities")

    def delete_features(self, entity_type: str, entity_id: str):
        """Delete features for an entity"""
        key = f"features:{entity_type}:{entity_id}"
        self.client.delete(key)

    def health_check(self) -> bool:
        """Check if the online store is healthy"""
        try:
            return self.client.ping()
        except redis.ConnectionError:
            return False

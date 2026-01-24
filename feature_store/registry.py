import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from feature_store.feature_definitions import (
    ALL_FEATURES, FeatureDefinition, EntityType, get_feature_by_name, get_features_by_entity
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureRegistry:
    """Central registry for feature metadata and lineage"""

    def __init__(self):
        self._features: Dict[str, FeatureDefinition] = {
            f.name: f for f in ALL_FEATURES
        }
        self._versions: Dict[str, List[Dict]] = {}

    def register_feature(self, feature: FeatureDefinition):
        """Register a new feature definition"""
        self._features[feature.name] = feature

        if feature.name not in self._versions:
            self._versions[feature.name] = []

        self._versions[feature.name].append({
            'version': feature.version,
            'registered_at': datetime.utcnow().isoformat(),
            'owner': feature.owner,
        })

        logger.info(f"Registered feature: {feature.name} v{feature.version}")

    def get_feature(self, name: str) -> Optional[FeatureDefinition]:
        """Get a feature definition by name"""
        return self._features.get(name)

    def list_features(self, entity_type: Optional[EntityType] = None,
                     active_only: bool = True) -> List[FeatureDefinition]:
        """List all registered features"""
        features = list(self._features.values())

        if entity_type:
            features = [f for f in features if f.entity_type == entity_type]

        if active_only:
            features = [f for f in features if f.is_active]

        return features

    def get_feature_lineage(self, name: str) -> Dict[str, Any]:
        """Get lineage information for a feature"""
        feature = self._features.get(name)
        if not feature:
            return {}

        return {
            'name': feature.name,
            'dependencies': feature.dependencies,
            'computation_logic': feature.computation_logic,
            'versions': self._versions.get(name, []),
        }

    def deactivate_feature(self, name: str):
        """Deactivate a feature"""
        if name in self._features:
            self._features[name].is_active = False
            logger.info(f"Deactivated feature: {name}")

    def get_feature_stats(self) -> Dict[str, Any]:
        """Get summary statistics about registered features"""
        features = list(self._features.values())
        return {
            'total_features': len(features),
            'active_features': sum(1 for f in features if f.is_active),
            'by_entity_type': {
                et.value: sum(1 for f in features if f.entity_type == et)
                for et in EntityType
            },
        }

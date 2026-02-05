import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelRegistry:
    """Simple model registry for tracking model versions"""

    def __init__(self):
        self.models: Dict[str, List[Dict]] = {}
        self.active_versions: Dict[str, str] = {}

    def register_model(self, name: str, version: str, metrics: Dict[str, float],
                      artifact_path: str, metadata: Optional[Dict] = None):
        """Register a new model version"""
        if name not in self.models:
            self.models[name] = []

        entry = {
            'version': version,
            'metrics': metrics,
            'artifact_path': artifact_path,
            'metadata': metadata or {},
            'registered_at': datetime.utcnow().isoformat(),
            'status': 'registered',
        }

        self.models[name].append(entry)
        logger.info(f"Registered model: {name} v{version}")

    def promote_model(self, name: str, version: str):
        """Promote a model version to active"""
        self.active_versions[name] = version

        for entry in self.models.get(name, []):
            if entry['version'] == version:
                entry['status'] = 'active'
            elif entry['status'] == 'active':
                entry['status'] = 'archived'

        logger.info(f"Promoted model: {name} v{version} to active")

    def get_active_version(self, name: str) -> Optional[Dict]:
        """Get the active model version"""
        version = self.active_versions.get(name)
        if not version:
            return None

        for entry in self.models.get(name, []):
            if entry['version'] == version:
                return entry
        return None

    def list_versions(self, name: str) -> List[Dict]:
        """List all versions of a model"""
        return self.models.get(name, [])

    def compare_versions(self, name: str, version_a: str, version_b: str) -> Dict[str, Any]:
        """Compare two model versions"""
        versions = {v['version']: v for v in self.models.get(name, [])}

        a = versions.get(version_a)
        b = versions.get(version_b)

        if not a or not b:
            return {'error': 'Version not found'}

        comparison = {'version_a': version_a, 'version_b': version_b, 'metrics': {}}

        all_metrics = set(a['metrics'].keys()) | set(b['metrics'].keys())
        for metric in all_metrics:
            val_a = a['metrics'].get(metric, 0)
            val_b = b['metrics'].get(metric, 0)
            comparison['metrics'][metric] = {
                'version_a': val_a,
                'version_b': val_b,
                'diff': val_b - val_a,
                'better': 'B' if val_b > val_a else 'A' if val_a > val_b else 'equal',
            }

        return comparison

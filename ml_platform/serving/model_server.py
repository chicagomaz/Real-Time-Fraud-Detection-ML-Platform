import logging
import time
from typing import Dict, Any, Optional
import numpy as np
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelServer:
    """Serve ML models for real-time inference"""

    def __init__(self, model_path: str = "./models"):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.model_version = None

    def load_model(self, version: Optional[str] = None):
        """Load model artifacts"""
        self.model = joblib.load(f"{self.model_path}/model.pkl")
        self.scaler = joblib.load(f"{self.model_path}/scaler.pkl")
        self.model_version = version or "latest"
        logger.info(f"Model loaded: version={self.model_version}")

    def predict(self, features: np.ndarray) -> Dict[str, Any]:
        """Make a single prediction"""
        start = time.time()

        scaled = self.scaler.transform(features.reshape(1, -1))
        probability = self.model.predict_proba(scaled)[0, 1]
        is_fraud = probability > 0.5

        latency_ms = (time.time() - start) * 1000

        return {
            'fraud_probability': float(probability),
            'is_fraud': bool(is_fraud),
            'risk_level': self._get_risk_level(probability),
            'confidence': float(abs(probability - 0.5) * 2),
            'latency_ms': latency_ms,
            'model_version': self.model_version,
        }

    def predict_batch(self, features: np.ndarray) -> list:
        """Make batch predictions"""
        scaled = self.scaler.transform(features)
        probabilities = self.model.predict_proba(scaled)[:, 1]

        results = []
        for prob in probabilities:
            results.append({
                'fraud_probability': float(prob),
                'is_fraud': bool(prob > 0.5),
                'risk_level': self._get_risk_level(prob),
            })

        return results

    def _get_risk_level(self, probability: float) -> str:
        if probability < 0.3:
            return "low"
        elif probability < 0.7:
            return "medium"
        return "high"

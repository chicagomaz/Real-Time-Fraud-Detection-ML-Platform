import logging
import random
from typing import Dict, Any, Optional
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ABTestingFramework:
    """A/B testing framework for model comparison"""

    def __init__(self):
        self.experiments: Dict[str, Dict] = {}
        self.results: Dict[str, list] = {}

    def create_experiment(self, name: str, model_a, model_b,
                         traffic_split: float = 0.5):
        """Create a new A/B test experiment"""
        self.experiments[name] = {
            'model_a': model_a,
            'model_b': model_b,
            'traffic_split': traffic_split,
            'active': True,
        }
        self.results[name] = []
        logger.info(f"Created experiment: {name} (split: {traffic_split})")

    def route_request(self, experiment_name: str, features: np.ndarray) -> Dict[str, Any]:
        """Route a request to the appropriate model"""
        experiment = self.experiments.get(experiment_name)
        if not experiment or not experiment['active']:
            raise ValueError(f"Experiment {experiment_name} not found or inactive")

        use_model_b = random.random() < experiment['traffic_split']
        model = experiment['model_b'] if use_model_b else experiment['model_a']
        variant = 'B' if use_model_b else 'A'

        prediction = model.predict(features)
        prediction['variant'] = variant
        prediction['experiment'] = experiment_name

        self.results[experiment_name].append({
            'variant': variant,
            'probability': prediction['fraud_probability'],
        })

        return prediction

    def get_experiment_results(self, experiment_name: str) -> Dict[str, Any]:
        """Get results for an experiment"""
        results = self.results.get(experiment_name, [])

        a_results = [r for r in results if r['variant'] == 'A']
        b_results = [r for r in results if r['variant'] == 'B']

        return {
            'experiment': experiment_name,
            'total_requests': len(results),
            'variant_a': {
                'count': len(a_results),
                'avg_probability': np.mean([r['probability'] for r in a_results]) if a_results else 0,
            },
            'variant_b': {
                'count': len(b_results),
                'avg_probability': np.mean([r['probability'] for r in b_results]) if b_results else 0,
            },
        }

    def stop_experiment(self, experiment_name: str):
        """Stop an experiment"""
        if experiment_name in self.experiments:
            self.experiments[experiment_name]['active'] = False
            logger.info(f"Stopped experiment: {experiment_name}")

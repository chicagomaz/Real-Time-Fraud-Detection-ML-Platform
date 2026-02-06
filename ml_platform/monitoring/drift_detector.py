import logging
from typing import Dict, Any, List, Optional
import numpy as np
from scipy import stats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DriftDetector:
    """Detect data and model drift"""

    def __init__(self, p_value_threshold: float = 0.05, psi_threshold: float = 0.2):
        self.p_value_threshold = p_value_threshold
        self.psi_threshold = psi_threshold
        self.reference_distributions: Dict[str, np.ndarray] = {}

    def set_reference(self, feature_name: str, values: np.ndarray):
        """Set reference distribution for a feature"""
        self.reference_distributions[feature_name] = values

    def detect_drift(self, feature_name: str, current_values: np.ndarray) -> Dict[str, Any]:
        """Detect drift for a single feature"""
        reference = self.reference_distributions.get(feature_name)
        if reference is None:
            return {'feature': feature_name, 'drift_detected': False, 'reason': 'no_reference'}

        # KS test
        ks_stat, ks_pvalue = stats.ks_2samp(reference, current_values)

        # PSI
        psi = self._calculate_psi(reference, current_values)

        drift_detected = ks_pvalue < self.p_value_threshold or psi > self.psi_threshold

        result = {
            'feature': feature_name,
            'drift_detected': drift_detected,
            'ks_statistic': float(ks_stat),
            'ks_pvalue': float(ks_pvalue),
            'psi': float(psi),
            'severity': self._classify_severity(psi),
        }

        if drift_detected:
            logger.warning(f"Drift detected for {feature_name}: PSI={psi:.4f}, KS p-value={ks_pvalue:.4f}")

        return result

    def detect_all_drift(self, current_data: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
        """Detect drift for all tracked features"""
        results = []
        for feature_name, values in current_data.items():
            result = self.detect_drift(feature_name, values)
            results.append(result)
        return results

    def _calculate_psi(self, reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
        """Calculate Population Stability Index"""
        min_val = min(reference.min(), current.min())
        max_val = max(reference.max(), current.max())
        bin_edges = np.linspace(min_val, max_val, bins + 1)

        ref_hist, _ = np.histogram(reference, bins=bin_edges)
        cur_hist, _ = np.histogram(current, bins=bin_edges)

        ref_pct = (ref_hist + 1) / (len(reference) + bins)
        cur_pct = (cur_hist + 1) / (len(current) + bins)

        psi = np.sum((cur_pct - ref_pct) * np.log(cur_pct / ref_pct))
        return psi

    def _classify_severity(self, psi: float) -> str:
        if psi < 0.1:
            return "none"
        elif psi < 0.2:
            return "moderate"
        return "severe"

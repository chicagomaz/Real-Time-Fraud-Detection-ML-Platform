import logging
from typing import Dict, Any, List
import numpy as np
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score,
    precision_recall_curve, confusion_matrix
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelValidator:
    """Validate model quality before deployment"""

    def __init__(self, min_auc: float = 0.85, min_precision: float = 0.80,
                 min_recall: float = 0.70, max_false_positive_rate: float = 0.15):
        self.min_auc = min_auc
        self.min_precision = min_precision
        self.min_recall = min_recall
        self.max_false_positive_rate = max_false_positive_rate

    def validate(self, y_true: np.ndarray, y_pred: np.ndarray,
                y_pred_proba: np.ndarray) -> Dict[str, Any]:
        """Run all validation checks"""
        metrics = self._compute_metrics(y_true, y_pred, y_pred_proba)
        checks = self._run_quality_checks(metrics)

        passed = all(c['passed'] for c in checks)

        result = {
            'passed': passed,
            'metrics': metrics,
            'checks': checks,
            'recommendation': 'DEPLOY' if passed else 'REJECT',
        }

        if passed:
            logger.info("Model validation PASSED - ready for deployment")
        else:
            failed = [c['name'] for c in checks if not c['passed']]
            logger.warning(f"Model validation FAILED - checks failed: {failed}")

        return result

    def _compute_metrics(self, y_true, y_pred, y_pred_proba) -> Dict[str, float]:
        """Compute all validation metrics"""
        cm = confusion_matrix(y_true, y_pred)
        tn, fp, fn, tp = cm.ravel()

        return {
            'auc_roc': roc_auc_score(y_true, y_pred_proba),
            'f1_score': f1_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred),
            'recall': recall_score(y_true, y_pred),
            'false_positive_rate': fp / (fp + tn) if (fp + tn) > 0 else 0,
            'true_positives': int(tp),
            'false_positives': int(fp),
            'true_negatives': int(tn),
            'false_negatives': int(fn),
        }

    def _run_quality_checks(self, metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """Run quality gate checks"""
        return [
            {
                'name': 'auc_check',
                'passed': metrics['auc_roc'] >= self.min_auc,
                'actual': metrics['auc_roc'],
                'threshold': self.min_auc,
            },
            {
                'name': 'precision_check',
                'passed': metrics['precision'] >= self.min_precision,
                'actual': metrics['precision'],
                'threshold': self.min_precision,
            },
            {
                'name': 'recall_check',
                'passed': metrics['recall'] >= self.min_recall,
                'actual': metrics['recall'],
                'threshold': self.min_recall,
            },
            {
                'name': 'fpr_check',
                'passed': metrics['false_positive_rate'] <= self.max_false_positive_rate,
                'actual': metrics['false_positive_rate'],
                'threshold': self.max_false_positive_rate,
            },
        ]

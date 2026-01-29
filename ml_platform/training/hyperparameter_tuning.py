import logging
from typing import Dict, Any, Optional
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
import xgboost as xgb
import mlflow

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HyperparameterTuner:
    """Hyperparameter tuning for fraud detection models"""

    def __init__(self, n_trials: int = 50, n_folds: int = 3):
        self.n_trials = n_trials
        self.n_folds = n_folds
        self.best_params = None
        self.best_score = 0.0

    def _get_param_space(self) -> list:
        """Define hyperparameter search space"""
        param_combinations = []

        for max_depth in [4, 6, 8, 10]:
            for learning_rate in [0.01, 0.05, 0.1, 0.2]:
                for n_estimators in [50, 100, 200]:
                    for subsample in [0.7, 0.8, 0.9]:
                        param_combinations.append({
                            'max_depth': max_depth,
                            'learning_rate': learning_rate,
                            'n_estimators': n_estimators,
                            'subsample': subsample,
                            'colsample_bytree': 0.8,
                            'eval_metric': 'auc',
                            'random_state': 42
                        })

        # Random sample if too many combinations
        if len(param_combinations) > self.n_trials:
            np.random.shuffle(param_combinations)
            param_combinations = param_combinations[:self.n_trials]

        return param_combinations

    def tune(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Run hyperparameter tuning"""
        param_space = self._get_param_space()
        skf = StratifiedKFold(n_splits=self.n_folds, shuffle=True, random_state=42)

        scale_pos_weight = len(y[y == 0]) / max(len(y[y == 1]), 1)

        for i, params in enumerate(param_space):
            params['scale_pos_weight'] = scale_pos_weight

            fold_scores = []
            for train_idx, val_idx in skf.split(X, y):
                X_train, X_val = X[train_idx], X[val_idx]
                y_train, y_val = y[train_idx], y[val_idx]

                model = xgb.XGBClassifier(**params)
                model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)

                y_pred_proba = model.predict_proba(X_val)[:, 1]
                fold_scores.append(roc_auc_score(y_val, y_pred_proba))

            mean_score = np.mean(fold_scores)

            if mean_score > self.best_score:
                self.best_score = mean_score
                self.best_params = params.copy()
                logger.info(f"Trial {i+1}/{len(param_space)}: New best AUC={mean_score:.4f}")

        logger.info(f"Best params: {self.best_params}, Best AUC: {self.best_score:.4f}")
        return self.best_params

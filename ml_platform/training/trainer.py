import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    roc_auc_score, precision_recall_curve, classification_report,
    confusion_matrix, f1_score, precision_score, recall_score
)
import xgboost as xgb
import mlflow
import mlflow.sklearn
import mlflow.xgboost
from google.cloud import bigquery
from google.cloud import aiplatform
import joblib
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FraudDetectionTrainer:
    """Train and evaluate fraud detection models"""

    def __init__(self,
                 project_id: str,
                 dataset_id: str = "feature_store",
                 model_name: str = "fraud_detection_xgboost"):
        self.project_id = project_id
        self.dataset_id = dataset_id
        self.model_name = model_name
        self.bq_client = bigquery.Client(project=project_id)
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}

    def load_training_data(self,
                          start_date: str,
                          end_date: str,
                          sample_size: Optional[int] = None) -> pd.DataFrame:
        """Load training data from BigQuery feature store"""

        query = f"""
        WITH training_data AS (
          SELECT
            amount, distance_from_home, days_since_last_transaction,
            hour_of_day, is_weekend, user_avg_amount, user_stddev_amount,
            user_total_transactions, user_category_diversity, user_avg_distance,
            user_weekend_transactions, user_night_transactions,
            merchant_fraud_rate, merchant_transaction_count, merchant_amount_stddev,
            transactions_last_hour, transactions_last_day,
            time_since_last, amount_change_ratio,
            is_fraud
          FROM `{self.project_id}.{self.dataset_id}.fraud_detection_features`
          WHERE DATE(feature_timestamp) BETWEEN @start_date AND @end_date
          {f'LIMIT {int(sample_size)}' if sample_size else ''}
        )
        SELECT * FROM training_data
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("start_date", "DATE", start_date),
                bigquery.ScalarQueryParameter("end_date", "DATE", end_date),
            ]
        )

        logger.info(f"Loading training data from {start_date} to {end_date}")
        df = self.bq_client.query(query, job_config=job_config).to_dataframe()
        logger.info(f"Loaded {len(df)} records with {df['is_fraud'].sum()} fraud cases")

        return df

    def prepare_features(self,
                        df: pd.DataFrame,
                        target_column: str = 'is_fraud',
                        fit_scaler: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features for training.

        Args:
            fit_scaler: If True, fits the scaler on this data (use for training set).
                       If False, uses previously fitted scaler (use for validation/test set).
        """
        X = df.drop(columns=[target_column])
        y = df[target_column]

        X = X.fillna(X.median())

        numerical_features = X.select_dtypes(include=[np.number]).columns
        if fit_scaler:
            X[numerical_features] = self.scaler.fit_transform(X[numerical_features])
        else:
            X[numerical_features] = self.scaler.transform(X[numerical_features])

        categorical_features = X.select_dtypes(include=['object']).columns
        for col in categorical_features:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
            if fit_scaler:
                X[col] = self.label_encoders[col].fit_transform(X[col].astype(str))
            else:
                X[col] = self.label_encoders[col].transform(X[col].astype(str))

        return X.values, y.values

    def train_model(self,
                   X_train: np.ndarray,
                   y_train: np.ndarray,
                   X_val: np.ndarray,
                   y_val: np.ndarray,
                   hyperparameters: Optional[Dict[str, Any]] = None) -> xgb.XGBClassifier:
        """Train XGBoost model with MLflow tracking"""

        default_params = {
            'n_estimators': 100,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'scale_pos_weight': len(y_train[y_train==0]) / max(len(y_train[y_train==1]), 1),
            'eval_metric': 'auc',
            'random_state': 42
        }

        if hyperparameters:
            default_params.update(hyperparameters)

        with mlflow.start_run(run_name=f"{self.model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
            mlflow.log_params(default_params)
            mlflow.log_param("train_size", len(X_train))
            mlflow.log_param("val_size", len(X_val))
            mlflow.log_param("fraud_ratio_train", sum(y_train) / len(y_train))

            self.model = xgb.XGBClassifier(**default_params)
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False
            )

            y_pred = self.model.predict(X_val)
            y_pred_proba = self.model.predict_proba(X_val)[:, 1]

            metrics = {
                'auc_roc': roc_auc_score(y_val, y_pred_proba),
                'f1_score': f1_score(y_val, y_pred),
                'precision': precision_score(y_val, y_pred),
                'recall': recall_score(y_val, y_pred)
            }

            mlflow.log_metrics(metrics)

            mlflow.xgboost.log_model(
                self.model,
                artifact_path="model",
                registered_model_name=self.model_name
            )

            feature_importance = pd.DataFrame({
                'feature': [f'feature_{i}' for i in range(X_train.shape[1])],
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)

            mlflow.log_dict(feature_importance.to_dict(), "feature_importance.json")

            cm = confusion_matrix(y_val, y_pred)
            mlflow.log_dict({
                'true_negatives': int(cm[0, 0]),
                'false_positives': int(cm[0, 1]),
                'false_negatives': int(cm[1, 0]),
                'true_positives': int(cm[1, 1])
            }, "confusion_matrix.json")

            logger.info(f"Model training completed. AUC-ROC: {metrics['auc_roc']:.4f}")

        return self.model

    def cross_validate(self, X: np.ndarray, y: np.ndarray, n_splits: int = 5) -> Dict[str, float]:
        """Perform cross-validation"""
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
        cv_scores = {'auc_roc': [], 'f1_score': [], 'precision': [], 'recall': []}

        for fold, (train_idx, val_idx) in enumerate(skf.split(X, y)):
            X_train, X_val = X[train_idx], X[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]

            model = xgb.XGBClassifier(
                n_estimators=100, max_depth=6,
                scale_pos_weight=len(y_train[y_train==0]) / max(len(y_train[y_train==1]), 1),
                random_state=42
            )
            model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)

            y_pred = model.predict(X_val)
            y_pred_proba = model.predict_proba(X_val)[:, 1]

            cv_scores['auc_roc'].append(roc_auc_score(y_val, y_pred_proba))
            cv_scores['f1_score'].append(f1_score(y_val, y_pred))
            cv_scores['precision'].append(precision_score(y_val, y_pred))
            cv_scores['recall'].append(recall_score(y_val, y_pred))

        cv_results = {}
        for metric, scores in cv_scores.items():
            cv_results[f'{metric}_mean'] = np.mean(scores)
            cv_results[f'{metric}_std'] = np.std(scores)

        logger.info(f"Cross-validation completed: {cv_results}")
        return cv_results

    def save_model(self, model_path: str):
        """Save model artifacts"""
        if self.model is None:
            raise ValueError("No model to save - call train_model() first")
        joblib.dump(self.model, f"{model_path}/model.pkl")
        joblib.dump(self.scaler, f"{model_path}/scaler.pkl")

        if self.label_encoders:
            joblib.dump(self.label_encoders, f"{model_path}/label_encoders.pkl")

        metadata = {
            'model_name': self.model_name,
            'model_type': 'XGBClassifier',
            'trained_at': datetime.now().isoformat(),
            'features': list(range(self.model.n_features_in_)),
            'project_id': self.project_id
        }

        with open(f"{model_path}/metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Model saved to {model_path}")


if __name__ == "__main__":
    trainer = FraudDetectionTrainer(
        project_id="your-gcp-project",
        dataset_id="feature_store"
    )

    df = trainer.load_training_data("2024-01-01", "2024-03-31", sample_size=100000)
    X, y = trainer.prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = trainer.train_model(X_train, y_train, X_test, y_test)
    cv_results = trainer.cross_validate(X, y)
    trainer.save_model("./models")

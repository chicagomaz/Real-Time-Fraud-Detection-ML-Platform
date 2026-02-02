import logging
from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime
from google.cloud import bigquery

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BatchPredictor:
    """Batch prediction for offline scoring"""

    def __init__(self, model_server, project_id: str, dataset_id: str = "feature_store"):
        self.model_server = model_server
        self.project_id = project_id
        self.dataset_id = dataset_id
        self.bq_client = bigquery.Client(project=project_id)

    def predict_batch(self, query: str, output_table: str) -> Dict[str, Any]:
        """Run batch predictions on a BigQuery query"""
        logger.info("Loading batch data...")
        df = self.bq_client.query(query).to_dataframe()

        feature_columns = [
            'amount', 'distance_from_home', 'days_since_last_transaction',
            'hour_of_day', 'is_weekend', 'user_avg_amount', 'user_stddev_amount',
            'user_total_transactions', 'user_category_diversity', 'user_avg_distance',
            'user_weekend_transactions', 'user_night_transactions',
            'merchant_fraud_rate', 'merchant_transaction_count', 'merchant_amount_stddev',
            'transactions_last_hour', 'transactions_last_day',
            'time_since_last', 'amount_change_ratio'
        ]

        features = df[feature_columns].fillna(0).values

        logger.info(f"Running predictions on {len(features)} records...")
        results = self.model_server.predict_batch(features)

        df['fraud_probability'] = [r['fraud_probability'] for r in results]
        df['predicted_fraud'] = [r['is_fraud'] for r in results]
        df['risk_level'] = [r['risk_level'] for r in results]
        df['predicted_at'] = datetime.utcnow()

        # Write results to BigQuery
        table_ref = f"{self.project_id}.{self.dataset_id}.{output_table}"
        job_config = bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        )

        job = self.bq_client.load_table_from_dataframe(df, table_ref, job_config=job_config)
        job.result()

        summary = {
            'total_predictions': len(results),
            'fraud_predicted': sum(1 for r in results if r['is_fraud']),
            'high_risk': sum(1 for r in results if r['risk_level'] == 'high'),
        }

        logger.info(f"Batch prediction complete: {summary}")
        return summary

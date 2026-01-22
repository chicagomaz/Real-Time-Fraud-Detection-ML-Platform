import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import pandas as pd
from google.cloud import bigquery

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BigQueryOfflineStore:
    """Offline feature store backed by BigQuery"""

    def __init__(self, project_id: str, dataset_id: str = "feature_store"):
        self.project_id = project_id
        self.dataset_id = dataset_id
        self.client = bigquery.Client(project=project_id)

    def get_user_features(self, user_id: str, as_of: Optional[datetime] = None) -> Dict[str, Any]:
        """Get user features as of a specific timestamp"""
        timestamp = as_of or datetime.utcnow()

        query = f"""
        SELECT *
        FROM `{self.project_id}.{self.dataset_id}.user_features`
        WHERE user_id = @user_id
          AND feature_timestamp <= @timestamp
        ORDER BY feature_timestamp DESC
        LIMIT 1
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("user_id", "STRING", user_id),
                bigquery.ScalarQueryParameter("timestamp", "TIMESTAMP", timestamp),
            ]
        )

        result = self.client.query(query, job_config=job_config).to_dataframe()

        if result.empty:
            return {}

        return result.iloc[0].to_dict()

    def get_merchant_features(self, merchant_id: str, as_of: Optional[datetime] = None) -> Dict[str, Any]:
        """Get merchant features as of a specific timestamp"""
        timestamp = as_of or datetime.utcnow()

        query = f"""
        SELECT *
        FROM `{self.project_id}.{self.dataset_id}.merchant_features`
        WHERE merchant_id = @merchant_id
          AND feature_timestamp <= @timestamp
        ORDER BY feature_timestamp DESC
        LIMIT 1
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("merchant_id", "STRING", merchant_id),
                bigquery.ScalarQueryParameter("timestamp", "TIMESTAMP", timestamp),
            ]
        )

        result = self.client.query(query, job_config=job_config).to_dataframe()

        if result.empty:
            return {}

        return result.iloc[0].to_dict()

    def get_training_dataset(self, start_date: str, end_date: str,
                            features: Optional[List[str]] = None) -> pd.DataFrame:
        """Get training dataset with point-in-time correct features"""
        feature_cols = ", ".join(features) if features else "*"

        query = f"""
        SELECT {feature_cols}
        FROM `{self.project_id}.{self.dataset_id}.training_data_v1`
        WHERE DATE(event_timestamp) BETWEEN @start_date AND @end_date
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("start_date", "DATE", start_date),
                bigquery.ScalarQueryParameter("end_date", "DATE", end_date),
            ]
        )

        return self.client.query(query, job_config=job_config).to_dataframe()

    def write_features(self, table_name: str, df: pd.DataFrame):
        """Write features to BigQuery"""
        table_ref = f"{self.project_id}.{self.dataset_id}.{table_name}"

        job_config = bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        )

        job = self.client.load_table_from_dataframe(df, table_ref, job_config=job_config)
        job.result()

        logger.info(f"Wrote {len(df)} rows to {table_ref}")

-- Create dataset for feature store
CREATE SCHEMA IF NOT EXISTS `project-id.feature_store`
OPTIONS(
  description="Centralized feature store for ML models",
  location="us-central1"
);

CREATE OR REPLACE TABLE `feature_store.user_features` (
  user_id STRING NOT NULL,
  feature_timestamp TIMESTAMP NOT NULL,
  avg_transaction_amount FLOAT64,
  transaction_count_7d INT64,
  transaction_count_30d INT64,
  unique_merchants_30d INT64,
  unique_categories_30d INT64,
  avg_time_between_transactions FLOAT64,
  spending_velocity FLOAT64,
  weekend_transaction_ratio FLOAT64,
  night_transaction_ratio FLOAT64,
  max_single_transaction FLOAT64,
  stddev_transaction_amount FLOAT64,
  days_since_first_transaction INT64,
  total_lifetime_spending FLOAT64,
  fraud_rate_historical FLOAT64,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(feature_timestamp)
CLUSTER BY user_id;

CREATE OR REPLACE TABLE `feature_store.merchant_features` (
  merchant_id STRING NOT NULL,
  feature_timestamp TIMESTAMP NOT NULL,
  merchant_category STRING,
  avg_transaction_amount FLOAT64,
  transaction_volume_7d INT64,
  unique_users_7d INT64,
  fraud_rate_7d FLOAT64,
  fraud_rate_30d FLOAT64,
  high_risk_time_ratio FLOAT64,
  refund_rate FLOAT64,
  merchant_risk_score FLOAT64,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(feature_timestamp)
CLUSTER BY merchant_id;

CREATE OR REPLACE TABLE `feature_store.realtime_features` (
  entity_id STRING NOT NULL,
  entity_type STRING NOT NULL,
  feature_name STRING NOT NULL,
  feature_value STRING,
  feature_timestamp TIMESTAMP NOT NULL,
  ttl_seconds INT64 DEFAULT 3600,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(feature_timestamp)
CLUSTER BY entity_id, entity_type;

CREATE OR REPLACE TABLE `feature_store.feature_metadata` (
  feature_name STRING NOT NULL,
  feature_type STRING NOT NULL,
  entity_type STRING NOT NULL,
  description STRING,
  owner STRING,
  version STRING,
  computation_logic STRING,
  dependencies ARRAY<STRING>,
  sla_seconds INT64,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE OR REPLACE TABLE `feature_store.training_datasets` (
  dataset_id STRING NOT NULL,
  model_name STRING,
  features_used ARRAY<STRING>,
  label_column STRING,
  num_rows INT64,
  num_positive_labels INT64,
  num_negative_labels INT64,
  date_range_start DATE,
  date_range_end DATE,
  created_by STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

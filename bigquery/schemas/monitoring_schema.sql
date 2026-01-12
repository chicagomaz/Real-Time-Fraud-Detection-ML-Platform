-- Monitoring Schema for Feature and Model Quality

CREATE OR REPLACE TABLE `feature_store.feature_quality_metrics` (
  metric_id STRING NOT NULL,
  feature_name STRING NOT NULL,
  metric_type STRING NOT NULL,
  metric_value FLOAT64,
  threshold_value FLOAT64,
  is_alert BOOL DEFAULT FALSE,
  computed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(computed_at);

CREATE OR REPLACE TABLE `feature_store.model_performance_metrics` (
  model_name STRING NOT NULL,
  model_version STRING NOT NULL,
  metric_name STRING NOT NULL,
  metric_value FLOAT64,
  prediction_count INT64,
  evaluation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(evaluation_timestamp);

CREATE OR REPLACE TABLE `feature_store.prediction_logs` (
  prediction_id STRING NOT NULL,
  transaction_id STRING NOT NULL,
  model_name STRING NOT NULL,
  model_version STRING NOT NULL,
  fraud_probability FLOAT64,
  predicted_label BOOL,
  actual_label BOOL,
  latency_ms FLOAT64,
  features_used STRING,
  predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(predicted_at)
CLUSTER BY model_name;

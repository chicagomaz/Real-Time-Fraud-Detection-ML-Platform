-- Training Dataset Schema
CREATE OR REPLACE TABLE `feature_store.training_data_v1` (
  transaction_id STRING NOT NULL,
  user_id STRING NOT NULL,
  merchant_id STRING NOT NULL,
  event_timestamp TIMESTAMP NOT NULL,
  amount FLOAT64,
  distance_from_home FLOAT64,
  days_since_last_transaction INT64,
  hour_of_day INT64,
  is_weekend BOOL,
  user_avg_amount FLOAT64,
  user_stddev_amount FLOAT64,
  user_total_transactions INT64,
  user_category_diversity INT64,
  user_avg_distance FLOAT64,
  user_weekend_transactions INT64,
  user_night_transactions INT64,
  merchant_fraud_rate FLOAT64,
  merchant_transaction_count INT64,
  merchant_amount_stddev FLOAT64,
  transactions_last_hour INT64,
  transactions_last_day INT64,
  time_since_last FLOAT64,
  amount_change_ratio FLOAT64,
  is_fraud BOOL,
  feature_version STRING DEFAULT 'v1',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(event_timestamp)
CLUSTER BY user_id, merchant_id;

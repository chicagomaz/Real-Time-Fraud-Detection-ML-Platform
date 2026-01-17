-- BigQuery ML Fraud Detection Model
CREATE OR REPLACE MODEL `feature_store.fraud_detection_bqml`
OPTIONS(
  model_type='BOOSTED_TREE_CLASSIFIER',
  input_label_cols=['is_fraud'],
  max_iterations=100,
  learn_rate=0.1,
  max_tree_depth=6,
  subsample=0.8,
  data_split_method='AUTO_SPLIT',
  enable_global_explain=TRUE
) AS
SELECT
  amount, distance_from_home, days_since_last_transaction,
  hour_of_day, CAST(is_weekend AS INT64) as is_weekend,
  user_avg_amount, user_stddev_amount, user_total_transactions,
  user_category_diversity, merchant_fraud_rate, merchant_transaction_count,
  transactions_last_hour, transactions_last_day,
  time_since_last, amount_change_ratio,
  is_fraud
FROM `feature_store.training_data_v1`
WHERE event_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY);

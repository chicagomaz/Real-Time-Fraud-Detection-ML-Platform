-- Gold Layer: Aggregated user features
CREATE OR REFRESH STREAMING LIVE TABLE user_transaction_features
COMMENT "Real-time user transaction features for ML"
AS SELECT
  user_id,
  window.start as window_start,
  window.end as window_end,
  COUNT(*) as transaction_count,
  SUM(amount) as total_amount,
  AVG(amount) as avg_amount,
  STDDEV(amount) as stddev_amount,
  MAX(amount) as max_amount,
  MIN(amount) as min_amount,
  COUNT(DISTINCT merchant_category) as unique_categories,
  COUNT(DISTINCT merchant_id) as unique_merchants,
  SUM(CASE WHEN is_weekend = true THEN 1 ELSE 0 END) as weekend_transactions,
  SUM(CASE WHEN is_remote_transaction = 1 THEN 1 ELSE 0 END) as remote_transactions,
  AVG(distance_from_home) as avg_distance_from_home,
  MAX(distance_from_home) as max_distance_from_home,
  PERCENTILE_APPROX(amount, 0.5) as median_amount,
  PERCENTILE_APPROX(amount, 0.95) as p95_amount
FROM STREAM(live.silver_transactions)
GROUP BY
  user_id,
  window(timestamp, "5 minutes", "1 minute");

-- Feature Quality Monitoring
CREATE OR REFRESH LIVE TABLE feature_quality_metrics
COMMENT "Monitor feature quality and data drift"
AS SELECT
  'user_transaction_features' as table_name,
  current_timestamp() as metric_timestamp,
  COUNT(*) as total_records,
  COUNT(DISTINCT user_id) as unique_users,
  AVG(transaction_count) as avg_transactions_per_user,
  STDDEV(transaction_count) as stddev_transactions,
  MIN(window_start) as earliest_window,
  MAX(window_end) as latest_window,
  SUM(CASE WHEN transaction_count = 0 THEN 1 ELSE 0 END) as empty_windows,
  AVG(total_amount) as avg_total_amount
FROM live.user_transaction_features

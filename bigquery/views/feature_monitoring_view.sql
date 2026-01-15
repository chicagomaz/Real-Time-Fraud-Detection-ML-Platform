-- Feature Monitoring View
CREATE OR REPLACE VIEW `feature_store.v_feature_health` AS
WITH feature_stats AS (
  SELECT
    'user_features' as source_table,
    COUNT(*) as total_records,
    COUNT(DISTINCT user_id) as unique_entities,
    COUNTIF(avg_transaction_amount IS NULL) as null_avg_amount,
    COUNTIF(transaction_count_7d IS NULL) as null_txn_count_7d,
    AVG(avg_transaction_amount) as mean_avg_amount,
    STDDEV(avg_transaction_amount) as std_avg_amount,
    MAX(updated_at) as last_updated,
    TIMESTAMP_DIFF(CURRENT_TIMESTAMP(), MAX(updated_at), MINUTE) as minutes_since_update
  FROM `feature_store.user_features`
  WHERE feature_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
)
SELECT
  *,
  CASE
    WHEN minutes_since_update > 60 THEN 'STALE'
    WHEN SAFE_DIVIDE(null_avg_amount, total_records) > 0.1 THEN 'QUALITY_ISSUE'
    ELSE 'HEALTHY'
  END as health_status
FROM feature_stats;

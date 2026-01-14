-- Procedure to compute aggregated features
CREATE OR REPLACE PROCEDURE `feature_store.compute_aggregated_features`(
  IN lookback_days INT64,
  IN feature_timestamp TIMESTAMP
)
BEGIN
  INSERT INTO `feature_store.user_features`
  SELECT
    user_id, feature_timestamp,
    AVG(amount) as avg_transaction_amount,
    COUNTIF(timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL 7 DAY)) as transaction_count_7d,
    COUNT(*) as transaction_count_30d,
    COUNT(DISTINCT merchant_id) as unique_merchants_30d,
    COUNT(DISTINCT merchant_category) as unique_categories_30d,
    AVG(TIMESTAMP_DIFF(timestamp, LAG(timestamp) OVER (PARTITION BY user_id ORDER BY timestamp), SECOND)) as avg_time_between_transactions,
    SAFE_DIVIDE(SUM(amount), TIMESTAMP_DIFF(MAX(timestamp), MIN(timestamp), DAY)) as spending_velocity,
    SAFE_DIVIDE(COUNTIF(is_weekend), COUNT(*)) as weekend_transaction_ratio,
    SAFE_DIVIDE(COUNTIF(EXTRACT(HOUR FROM timestamp) BETWEEN 22 AND 6), COUNT(*)) as night_transaction_ratio,
    MAX(amount) as max_single_transaction,
    STDDEV(amount) as stddev_transaction_amount,
    TIMESTAMP_DIFF(feature_timestamp, MIN(timestamp), DAY) as days_since_first_transaction,
    SUM(amount) as total_lifetime_spending,
    SAFE_DIVIDE(COUNTIF(is_fraud), COUNT(*)) as fraud_rate_historical,
    CURRENT_TIMESTAMP() as created_at,
    CURRENT_TIMESTAMP() as updated_at
  FROM `silver_transactions`
  WHERE timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL lookback_days DAY)
    AND timestamp < feature_timestamp
  GROUP BY user_id;

  INSERT INTO `feature_store.merchant_features`
  SELECT
    merchant_id, feature_timestamp,
    ANY_VALUE(merchant_category) as merchant_category,
    AVG(amount) as avg_transaction_amount,
    COUNTIF(timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL 7 DAY)) as transaction_volume_7d,
    COUNT(DISTINCT user_id) as unique_users_7d,
    SAFE_DIVIDE(
      COUNTIF(is_fraud AND timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL 7 DAY)),
      NULLIF(COUNTIF(timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL 7 DAY)), 0)
    ) as fraud_rate_7d,
    SAFE_DIVIDE(COUNTIF(is_fraud), COUNT(*)) as fraud_rate_30d,
    SAFE_DIVIDE(COUNTIF(EXTRACT(HOUR FROM timestamp) BETWEEN 22 AND 6), COUNT(*)) as high_risk_time_ratio,
    0.0 as refund_rate,
    CASE
      WHEN SAFE_DIVIDE(COUNTIF(is_fraud), COUNT(*)) > 0.1 THEN 0.9
      WHEN SAFE_DIVIDE(COUNTIF(is_fraud), COUNT(*)) > 0.05 THEN 0.7
      WHEN SAFE_DIVIDE(COUNTIF(is_fraud), COUNT(*)) > 0.02 THEN 0.5
      ELSE 0.3
    END as merchant_risk_score,
    CURRENT_TIMESTAMP() as created_at,
    CURRENT_TIMESTAMP() as updated_at
  FROM `silver_transactions`
  WHERE timestamp >= TIMESTAMP_SUB(feature_timestamp, INTERVAL lookback_days DAY)
    AND timestamp < feature_timestamp
  GROUP BY merchant_id;
END;

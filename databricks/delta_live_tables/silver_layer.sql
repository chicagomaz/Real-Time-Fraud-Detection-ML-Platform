-- Silver Layer: Cleaned and enriched transactions
CREATE OR REFRESH STREAMING LIVE TABLE silver_transactions (
  CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW,
  CONSTRAINT valid_user EXPECT (user_id IS NOT NULL) ON VIOLATION DROP ROW
)
COMMENT "Cleaned transaction data with quality checks"
AS SELECT
  transaction_id,
  user_id,
  merchant_id,
  amount,
  merchant_category,
  timestamp,
  location,
  user_location,
  distance_from_home,
  days_since_last_transaction,
  is_weekend,
  hour_of_day,
  device_id,
  is_fraud,
  ingestion_timestamp,
  transaction_date,
  CASE
    WHEN hour_of_day BETWEEN 0 AND 6 THEN 'night'
    WHEN hour_of_day BETWEEN 7 AND 12 THEN 'morning'
    WHEN hour_of_day BETWEEN 13 AND 18 THEN 'afternoon'
    ELSE 'evening'
  END as time_of_day,
  CASE
    WHEN distance_from_home > 500 THEN 1
    ELSE 0
  END as is_remote_transaction
FROM STREAM(live.bronze_transactions)
